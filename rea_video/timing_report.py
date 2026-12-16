"""Summarize local timing events, including incomplete runs. No network or model access."""
from __future__ import annotations

import html
import json
import logging
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

from . import timing_insights
from .timing_html import _duration as duration, render

_COMMAND = {"audio": "合入听音与转写", "survey": "看图预览", "decompose": "拆解视频", "review": "准备看图复核", "apply-review": "并入复核",
            "moments": "分析特殊时刻", "frames": "提取场景", "stems": "音轨分离", "plan": "复刻方案", "pdf": "导出 PDF"}
_GROUP = {"setup": "启动", "local": "本机", "model": "模型流程", "api": "接口", "download": "下载",
          "external": "外部程序", "queue": "等待调用名额", "response": "接口回复", "backoff": "等待", "wait": "并行等待", "report": "报告"}
_ERROR = {"dns": "域名解析失败", "tls": "加密连接或证书异常", "timeout": "等待超时", "connection": "连接中断",
          "refused": "连接被拒绝", "unreachable": "无法连接目标网络", "memory": "内存不足", "disk": "磁盘已满",
          "missing": "文件或程序不存在", "permission": "权限不足", "tools": "缺少 FFmpeg 或 FFprobe",
          "media": "视频读取或解码失败", "configuration": "配置或输入错误", "interrupt": "手动中断",
          "process": "外部程序退出异常", "format": "数据格式异常", "other": "执行错误"}
_STATUS = {"ok": "已完成", "error": "出错", "interrupted": "已中断"}
_OPTIONS = {"use_vlm": "视觉模型", "ocr": "文字识别", "packaging": "剪辑包装", "stems": "音轨分离",
            "speakers": "说话人分离", "asr": "允许本地转写", "agent_audio": "交给当前智能体听音", "survey": "模型预览", "whole_vlm": "整片判读", "moments": "特殊时刻"}
_TAG = '<template id="senlin-timing-v1">'
_MARKER = "<!doctype html>\n<!-- senlin-video timing v1 -->"


def _union(intervals):
    """Wall time covered by any interval. A parallel batch is not a sum of worker times."""
    total = right = 0.0
    for a, b in sorted(intervals):
        total += max(0.0, b - max(right, a))
        right = max(right, b)
    return round(total, 6)


def _events(path):
    with path.open("rb") as f:
        for raw in f:
            try:
                row = json.loads(raw)
            except (UnicodeError, ValueError):
                if not raw.endswith(b"\n"):  # killed in the middle of a write
                    break
                raise
            yield row


def _session(folder, latest=None):
    """Each new decompose starts fresh, except survey rounds immediately preceding it."""
    collected = []
    seen_main = False
    for path in sorted(folder.glob("*T*Z-*-*.jsonl"), reverse=True):
        if latest and path.name > latest.name:
            continue
        if collected and (seen_main or collected[-1][0]["command"] == "survey") and not path.name.endswith("-survey.jsonl"):
            break
        try:
            events = list(_events(path))
        except (OSError, ValueError):
            if not collected:
                raise
            break  # a damaged previous file must not hide a fresh run
        if not events or events[0].get("schema") != 1:
            continue
        cmd = events[0]["command"]
        if collected and cmd == "survey" and events[-1].get("status") in ("error", "interrupted"):
            break
        if cmd == "survey" and collected and collected[-1][0]["command"] == "survey":
            if not any(e.get("group") == "handoff" for e in events):
                break
        if collected and cmd == "stems":
            break
        collected.append(events)
        if cmd == "stems":
            break
        seen_main = seen_main or cmd == "decompose"
    if not collected:
        raise ValueError("No timing events")
    return collected[::-1]


def _label(e):
    return e["name"] + (f"（镜头 {e['shot']}）" if "shot" in e else "")


def _failure(e):
    if e.get("error") == "http":
        return f"HTTP {e['http_status']}"
    if e.get("returncode"):
        return f"程序退出码 {e['returncode']}"
    return _ERROR.get(e.get("error"), "执行错误")


def _collect(logs):
    runs, spans, notes, samples = [], [], [], []
    start = datetime.fromisoformat(logs[0][0]["utc"])
    right = 0.0
    for index, events in enumerate(logs):
        header, last = events[0], events[-1]
        ts = datetime.fromisoformat(header["utc"])
        offset = max(0.0, (ts - start).total_seconds())
        cmd = _COMMAND.get(header["command"], "视频任务")
        if header["command"] == "plan":
            plan = next((e for e in reversed(events) if e.get("name") == "提示词编排"), {})
            if plan.get("units"):
                cmd = "复刻方案终稿" if plan["units"] == plan.get("ready") else (
                    "复刻方案草稿" if not plan.get("ready") else "复刻方案部分完成")
        end = next((e for e in reversed(events) if e["event"] == "finish"), {})
        wall = end.get("t", last["t"])
        state = _STATUS.get(end.get("status"), "运行中或中途停止")
        if state == "已完成" and any(e.get("group") == "handoff" for e in events):
            state = "等待听音" if any(e.get("name") == "等待智能体听音" for e in events) else "等待看图"
        runs.append(dict(name=cmd, start_s=offset, seconds=wall, status=state, gap_s=max(0.0, offset - right)))
        right = max(right, offset + wall)
        pending = {}
        failed = False
        for e in events:
            if e["event"] == "begin":
                parent = pending.get(e.get("parent"), {})
                e = dict(e, run=index)
                if "shot" not in e and "shot" in parent:
                    e["shot"] = parent["shot"]
                pending[e["seq"]] = e
            elif e["event"] == "end":
                begin = pending.pop(e["step"], None)
                if begin:
                    spans.append({**begin, **e, "seq": begin["seq"], "start": offset + begin["t"], "stop": offset + e["t"]})
                    failed |= bool(e.get("error"))
            elif e["event"] == "note":
                parent = pending.get(e.get("parent"))
                if parent and e.get("group") == "response":
                    parent["has_response"] = True
                if parent and "shot" in parent and "shot" not in e:
                    e = dict(e, shot=parent["shot"])
                notes.append(dict(e, run=index))
            elif e["event"] in ("machine", "pulse", "finish"):
                samples.append(dict(e, run=index))
        if state in ("出错", "已中断") and not failed and end.get("error"):
            notes.append(dict(group="error", name=cmd, run=index, error=end.get("error", "other"),
                              http_status=end.get("http_status")))
        for e in pending.values():
            spans.append({**e, "start": offset + e["t"], "stop": offset + wall,
                          "duration_s": max(0, wall - e["t"]), "unfinished": True})
    updated = (ts + timedelta(seconds=wall)).astimezone().strftime("%Y-%m-%d %H:%M:%S")
    active = _union((r["start_s"], r["start_s"] + r["seconds"]) for r in runs)
    return (dict(runs=runs, updated=updated, status=runs[-1]["status"], elapsed_s=round(right, 6), active_s=active,
                 gap_s=max(0, round(right - active, 6)), started=start.astimezone().strftime("%Y-%m-%d %H:%M:%S %z")),
            spans, notes, samples)


def _rank(spans):
    by_step = defaultdict(list)
    for e in spans:
        by_step[e["group"], e["name"]].append(e)
    steps = []
    for (kind, name), rows in by_step.items():
        worst = max(rows, key=lambda r: r["duration_s"])
        steps.append(dict(name=name, group=_GROUP.get(kind, kind), count=len(rows), max_s=worst["duration_s"],
                          shot=worst.get("shot"), errors=sum(bool(e.get("error")) for e in rows),
                          seconds=_union((e["start"], e["stop"]) for e in rows)))
    return sorted(steps, key=lambda s: -s["seconds"])


def _facts(notes, samples, spans, data):
    hw = next((r for r in samples if r["event"] == "machine"), {})
    meta = {k: v for row in notes if row["group"] in ("video", "config", "result") for k, v in row.items()}
    facts = {}
    if "width" in meta:
        facts["视频规格"] = (f"{meta['width']} × {meta['height']} · {meta['fps']:g} 帧/秒 · "
                         f"{meta['seconds']:g} 秒 · {meta['size_bytes']/1048576:.1f} MiB")
    if "shots" in meta:
        facts["镜头数"] = str(meta["shots"])
    if meta.get("fingerprint"):
        facts["视频指纹（部分）"] = meta["fingerprint"]
    settings = {k: meta[k] for k in _OPTIONS if k in meta}
    if settings:
        facts["请求开启的功能"] = "、".join(_OPTIONS[k] for k, v in settings.items()
                                          if v and (meta.get("use_vlm") or k not in ("survey", "whole_vlm"))) or "基础分析"
    if meta.get("use_vlm") and "workers" in meta and "max_shots_vlm" in meta:
        facts["模型并发设置"] = str(meta["workers"])
        facts["逐镜模型请求上限"] = str(meta["max_shots_vlm"])
    if meta.get("timeline") is not None:
        facts["使用预览时间线"] = "是" if meta["timeline"] else "否"
    if "vlm_status" in meta:
        state = {"ok": "成功", "off": "关闭", "partial": "部分成功", "failed": "失败", "not_configured": "未配置"}
        facts["逐镜模型判读"] = state.get(meta["vlm_status"], "未知")
        if meta.get("asked_shots"):
            facts["逐镜模型判读"] += f" · {meta['ok_shots']}/{meta['asked_shots']} 镜"
    if "calls" in meta and "reused" in meta:
        facts["文字识别"] = f"处理 {meta['calls']} 帧 · 复用 {meta['reused']} 帧"
    api = [s for s in spans if s["group"] == "api"]
    downloads = [s for s in spans if s["group"] == "download"]
    n_retry = sum(e["group"] == "retry" for e in notes)
    n_cache = sum(e["group"] == "cache" for e in notes)
    def covered(*groups):
        return _union((e["start"], e["stop"]) for e in spans if e["group"] in groups)
    data["metrics"] = dict(api_s=covered("api", "response"), backoff_s=covered("backoff"), download_s=covered("download"),
                           external_s=covered("external"), requests=len(api), retries=n_retry, cache_hits=n_cache,
                           fingerprint=meta.get("fingerprint"), options=settings, workers=meta.get("workers"),
                           max_shots_vlm=meta.get("max_shots_vlm"), timeline=meta.get("timeline"))
    facts["模型接口"] = f"{len(api)} 次请求 · {duration(covered('api', 'response'))}"
    facts["模型重试与缓存"] = f"重试 {n_retry} 次 · 缓存命中 {n_cache} 次"
    headers = [e["headers_s"] for e in api if "headers_s" in e]
    if headers:
        facts["发起请求至收到响应头（中位数）"] = duration(median(headers))
    if api:
        facts["模型请求总量（已记录）"] = f"{sum(e.get('sent_bytes', 0) for e in api)/1048576:.2f} MiB"
        facts["单次模型请求最长"] = duration(max(e["duration_s"] for e in api))
    if downloads:
        volume = sum(e.get("received_bytes", 0) for e in downloads)
        facts["资源下载"] = f"{len(downloads)} 次 · {volume/1048576:.1f} MiB · {duration(covered('download'))}"
    if "proxy" in meta:
        facts["检测到代理配置"] = "是，实际路径未知" if meta["proxy"] else "否，仍可能使用 VPN"
    if hw:
        if all(k in hw for k in ("system", "arch", "python", "version")):
            facts["环境"] = f"{hw['system']} {hw['arch']} · Python {hw['python']} · senlin-video {hw['version']}"
        if hw.get("processor"):
            facts["处理器"] = hw["processor"]
        if "cpus" in hw and "threads" in hw:
            facts["逻辑处理器 / 本地模型线程"] = f"{hw['cpus']} / {hw['threads']}"
        if "ffmpeg" in hw and "ffprobe" in hw:
            facts["媒体工具"] = "、".join(k for k in ("ffmpeg", "ffprobe") if hw[k]) or "未找到"
        if "disk_mb" in hw:
            facts["开始时磁盘可用"] = f"{hw['disk_mb']/1024:.1f} GiB"
    if "ram_mb" in hw:
        facts["系统内存"] = f"{hw['ram_mb']/1024:.1f} GiB"
        available = [s["available_mb"] for s in samples if "available_mb" in s]
        if available:
            facts["采样时最低可用内存"] = f"{min(available)/1024:.2f} GiB"
    if data["active_s"]:
        cpu = sum(s.get("cpu_s", 0) for s in samples if s["event"] == "finish")
        if cpu:
            facts["Python 平均占用（不含子进程）"] = f"约 {cpu/data['active_s']:.2f} 个逻辑核"
    return facts


def _diagnose(data, spans, notes):
    metrics, steps = data["metrics"], data["steps"]
    findings, issues = [], Counter()
    errors, codes = set(), set()
    # One exception can unwind through several layers. Count the original failure once.
    propagated = {(s["run"], s.get("parent"), s["error"]) for s in spans if s.get("error")}
    failed = []
    for e in spans + notes:
        if e.get("error"):
            if (e["run"], e.get("seq"), e["error"]) in propagated and "seq" in e:
                continue
            errors.add(e["error"])
            if e.get("http_status"):
                codes.add(e["http_status"])
            issues[f"{_label(e)} · {_failure(e)}"] += 1
            if e["run"] == len(data["runs"]) - 1:
                failed.append(e)
        if e.get("group") == "fallback":
            issues[_label(e) + ("（未安装或不可用）" if e.get("unavailable") else "")] += 1
        if e.get("vlm_status") in ("failed", "partial"):
            issues["模型判读没有全部成功，核对报告里的待确认镜头"] += 1
        if e.get("group") == "result" and e.get("errors"):
            issues["文字识别单帧失败"] += e["errors"]
        if e.get("group") == "result" and e.get("returncode"):
            issues[f"命令退出码 {e['returncode']}，请核对终端提示。"] += 1
    pending = [e for e in spans if e.get("unfinished") and e["run"] == len(data["runs"]) - 1]
    if pending:
        last = max(pending, key=lambda e: (e["group"] != "wait", e["start"]))
        recorded = "刚开始" if not last["duration_s"] else f"已记录 {duration(last['duration_s'])}"
        findings.append(f"「{_label(last)}」{recorded}，尚未记录结束。")
    if data["status"] == "等待听音":
        findings.append("等待智能体听音。无法收听时，运行本任务的 audio 命令，按选项补做本地转写。")
    if data["status"] == "等待看图":
        findings.append("程序在等待智能体看图。填好答案后在同一任务目录继续。")
    if data["status"] in ("已中断", "出错"):
        if failed:
            e = max(failed, key=lambda s: s.get("stop", 0))
            cost = f"这一步用了 {duration(e['duration_s'])}。" if "duration_s" in e else ""
            findings.append(f"「{_label(e)}」{_failure(e)}。{cost}")
            data["progress"]["current"] = _label(e)
        else:
            findings.append("命令未成功结束，请查看终端最后的提示。")

    parts = data["distribution"]
    if parts and (spans or data["gap_s"]):
        top = parts[0]
        message = f"用时最多的是「{top['name']}」，共 {duration(top['seconds'])}。"
        if top["name"] == "本机处理":
            local = next((s for s in steps if s["group"] == "本机"), None)
            if local:
                if local["name"] == "单镜头分析" and data["status"] == "已完成":
                    message += f"其中 {local['count']} 个镜头合计 {duration(local['seconds'])}，平均每镜 {duration(local['seconds']/local['count'])}。"
                    if local["shot"] is not None:
                        message += f"镜头 {local['shot']} 用时最长，{duration(local['max_s'])}。"
                else:
                    message += f"其中「{local['name']}」覆盖了 {duration(local['seconds'])}。"
        elif top["name"] == "模型接口":
            message += "包含请求上传、服务处理与接收，无法单独测出模型推理时间。"
        elif top["name"] == "运行间隔":
            message += "两次命令之间没有本机执行记录。"
        elif top["name"] == "多类工作同时进行":
            message += "多项工作重叠，这部分单独列出。"
        findings.append(message)
    if metrics["http_429"]:
        findings.append(f"模型接口返回 {metrics['http_429']} 次 HTTP 429。先检查额度、请求频率及共享账户的并发限制。")
    if metrics["api_timeouts"]:
        findings.append(f"模型请求超时 {metrics['api_timeouts']} 次。连接和服务排队都可能造成超时，暂时无法归因于 VPN。")
    if any(e.get("group") == "download" and e.get("http_status") == 429 for e in spans):
        findings.append("下载站返回 429。先检查下载服务的访问频率限制。")
    if codes & {401, 403, 407}:
        findings.append("访问被拒绝，先核对接口或代理授权。不要把密钥发给组员。")
    if any(c >= 500 for c in codes):
        findings.append("接口或下载站返回 5xx，请核对服务商、中转站和网关当时的状态。")
    if errors & {"dns", "tls"}:
        findings.append("检查域名解析、系统时间、证书和代理设置。")
    if errors & {"tools", "missing", "media", "permission", "disk"}:
        findings.append("先检查源视频、FFmpeg 和 FFprobe、输出盘空间及写入权限。")
    if "configuration" in errors:
        findings.append("检查配置文件和模型参数。为保护隐私，错误原文只在本机终端查看。")
    if "memory" in errors:
        findings.append("发生内存分配失败，请核对可用内存和并行任务数。")
    if data["gap_s"] and len(data["runs"]) > 1 and parts and parts[0]["name"] == "运行间隔":
        r = max(data["runs"], key=lambda row: row["gap_s"])
        findings.append(f"「{r['name']}」前间隔 {duration(r['gap_s'])}。程序看不到智能体内部的推理、排队或用户操作。")
    if metrics["download_s"]:
        findings.append(f"资源下载覆盖 {duration(metrics['download_s'])}。首次下载可能比使用缓存慢。")
    if metrics["backoff_s"]:
        findings.append(f"重试或轮询等待覆盖了 {duration(metrics['backoff_s'])}，可在步骤中区分原因。")
    if metrics["retries"] or metrics["cache_hits"]:
        findings.append(f"模型重试 {metrics['retries']} 次，复用缓存 {metrics['cache_hits']} 次。")
    if metrics["external_s"]:
        findings.append("外部模型程序的用时包含启动、排队和生成，需要结合该程序的记录判断。")
    if not metrics["requests"] and not metrics["external_s"] and not metrics["download_s"] and data["status"] == "已完成":
        findings.append("程序没有直接调用模型或下载资源。智能体自己处理的时间可能在运行间隔里。")
    data["findings"] = findings or ["本次未记录到具体步骤。" if data["status"] == "已完成" else "正在收集步骤记录。"]
    data["issues"] = [f"{k}（{n} 次）" if n > 1 else k for k, n in issues.items()]
    data["requests"] = [
        dict(name=_label(s), start_s=round(s["start"], 6), seconds=s["duration_s"],
             waiting=s.get("pre_response_s", s.get("headers_s")), read=s.get("read_s"),
             outcome=_failure(s) if s.get("error") else
             "未记完" if s.get("unfinished") else "已结束")
        for s in sorted(spans, key=lambda x: x["start"]) if s["group"] in ("api", "download", "external")
    ]



def _audio_result(data, notes):
    """Show the final hearing route without copying the transcript or error text."""
    for event in reversed(notes):
        name = event.get("name")
        if name == "等待智能体听音":
            return
        if name not in ("本地语音转写完成", "采用智能体听音结果", "沿用整片听音结果", "语音转写未完成"):
            continue
        if name == "语音转写未完成":
            status, level = "转写未完成", "warn"
            detail = ("本地语音识别组件未安装。" if event.get("unavailable") else "请检查音轨及本地语音模型是否就绪。")
            detail += "可用 doctor 核对，修复后运行 audio 补做，不必重新拆片。"
        else:
            count = event.get("lines", 0)
            status, level = (f"识别到 {count} 条台词" if count else "未转写出台词"), "ok"
            if name == "本地语音转写完成":
                engine = "SenseVoice" if event.get("sensevoice") else "Zipformer"
                detail = ("已自动转用本地 " if event.get("fallback") else "使用本地 ") + engine + " 完成转写。"
            else:
                detail = name + "，未重复调用本地识别。"
        data["checks"].append(dict(name="听音与台词", level=level, status=status, detail=detail))
        data["facts"]["听音方式"] = detail
        return


def summarize(logs, out=None):
    data, spans, notes, samples = _collect(logs)
    data["task_id"] = logs[-1][0].get("task_id")
    data["steps"] = _rank(spans)
    data["shots"] = [{"shot": s["shot"], "seconds": s["duration_s"],
                      "state": "未记完" if s.get("unfinished") else "出错" if s.get("error") else "完成"}
                     for s in spans if s["name"] == "单镜头分析" and "shot" in s]
    data["facts"] = _facts(notes, samples, spans, data)
    data["distribution"] = timing_insights.distribution(data["runs"], spans)
    timing_insights.progress(data, spans, notes)
    timing_insights.assess(data, samples, spans, notes)
    _diagnose(data, spans, notes)
    _audio_result(data, notes)
    if out is not None:
        from .timing_context import enrich
        enrich(data, out, datetime.fromisoformat(logs[0][0]["utc"]).timestamp())
        if data.get("gaps") and data["status"] == "已完成" and data["gap_s"] > data["active_s"]:
            peak = data["gaps"][0]
            longest = peak["parts"][0]
            text = (f"最长交接是「{peak['name']}」，用时 {duration(peak['seconds'])}。"
                    f"其中「{longest['name']}」占 {duration(longest['seconds'])}。")
            data["findings"] = [x for x in data["findings"] if "两次命令之间没有" not in x
                                and "前间隔 " not in x and "程序没有直接调用模型或下载" not in x]
            priority = any(c["level"] in ("bad", "warn") for c in data["checks"])
            data["findings"].insert(1 if priority else 0, text)
    return data


def write_report(out, log, *, live=False):
    # The inert data block lets two team members compare just the shareable HTML files.
    target = out / "timing.html"
    if target.exists():
        with target.open("rb") as existing:
            if not existing.read(len(_MARKER)).startswith(_MARKER.encode("ascii")):
                raise FileExistsError("timing.html already belongs to another document")
    data = summarize(_session(log.parent, log), out)
    embedded = _TAG + html.escape(json.dumps(data, ensure_ascii=False, allow_nan=False)) + "</template>"
    page = render(data).replace("<!doctype html>", _MARKER, 1).replace("</body>", embedded + "</body>")
    tmp = log.with_suffix(".tmp")
    try:
        tmp.write_text(page, encoding="utf-8", newline="\n")
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)
    if not live:
        logging.getLogger("rea_video").info("timing.html · %s · %s", data["status"], duration(data["elapsed_s"]))


def _read(path):
    if path.is_dir():
        if not (path / "timing").is_dir() and (path / "timing.html").is_file():
            return _read(path / "timing.html")
        return summarize(_session(path / "timing"), path)
    if path.suffix.lower() == ".jsonl":
        return summarize([list(_events(path))])
    body = path.read_text(encoding="utf-8")
    payload = body.split(_TAG, 1)[1].split("</template>", 1)[0]
    return json.loads(html.unescape(payload))


def _comparison(a, b, index):
    lines = [f"第 {index} 份与第 1 份相比"]
    ma, mb = a["metrics"], b["metrics"]
    if not ma["fingerprint"] or not mb["fingerprint"] or ma["fingerprint"] != mb["fingerprint"]:
        lines.append("视频指纹不同或缺失，不能确认是同一视频。")
    if any(ma.get(k) != mb.get(k) for k in ("options", "workers", "max_shots_vlm", "timeline")):
        lines.append("分析开关或模型并发设置不同。")
    if a["status"] != "已完成" or b["status"] != "已完成":
        lines.append("有记录未完整结束。请先查看异常和待处理步骤，再比较耗时。")
    if ma["requests"] or mb["requests"]:
        lines.append("请确认模型和接口是否相同。报告不包含模型名称或地址。")
    if ma["cache_hits"] != mb["cache_hits"] or bool(ma["download_s"]) != bool(mb["download_s"]):
        lines.append("下载或缓存条件不同，请在相同条件下再比较。")
    def timings(d):
        return {s["name"]: s["seconds"] for s in d["steps"] if s["group"] != "并行等待"}
    left, right = timings(a), timings(b)
    left["命令间隔"] = a["gap_s"]
    right["命令间隔"] = b["gap_s"]
    for name, key in (("全部模型请求", "api_s"), ("重试及轮询等待", "backoff_s"), ("全部资源下载", "download_s")):
        left[name], right[name] = ma[key], mb[key]
    for name in sorted(left.keys() | right.keys(), key=lambda k: (-abs(right.get(k, 0)-left.get(k, 0)), k)):
        if name not in left or name not in right:
            lines.append(f"  {name} · 仅第 {index if name in right else 1} 份有记录")
        elif right[name] != left[name]:
            delta = right[name] - left[name]
            lines.append(f"  {name} · {duration(left[name])} → {duration(right[name])}（{'多' if delta > 0 else '少'} {duration(abs(delta))}）")
    return lines


def describe(paths):
    reports = [_read(p) for p in paths]
    lines = []
    for index, d in enumerate(reports, 1):
        task = f" · 任务 {d['task_id']}" if d.get("task_id") else ""
        lines.append(f"第 {index} 份{task} · {d['status']} · 总计 {duration(d['elapsed_s'])} · "
                     f"程序 {duration(d['active_s'])} · 间隔 {duration(d['gap_s'])}")
        if d.get("progress"):
            progress = d["progress"]
            lines.append(f"记录至 {d['updated']} · {progress['current']}")
            lines.extend(f"{row['name']} · {row['done']}/{row['total']} {row['unit']}" for row in progress["counts"])
        lines.extend(d["findings"])
        for g in d.get("gaps", []):
            lines.append(f"  {g['name']} · {duration(g['seconds'])} · " +
                         "，".join(f"{p['name']} {duration(p['seconds'])}" for p in g["parts"]))
        lines.extend(f"{row['name']} · {row['status']} · {row['detail']}" for row in d.get("checks", ()))
        lines.extend("注意 · " + item for item in d["issues"])
        lines.extend(f"{k} · {v}" for k, v in d["facts"].items())
        if len(paths) == 1:
            lines.extend(f"{s['name']} · {duration(s['seconds'])} · {s['count']} 次" for s in d["steps"])
        elif index > 1:
            lines.extend(_comparison(reports[0], d, index))
    lines.append("并行或嵌套步骤会重叠，请勿相加。")
    return re.sub(r"[\x00-\x09\x0b-\x1f\x7f]", "", "\n".join(lines))
