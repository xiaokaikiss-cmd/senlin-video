"""Explain the pauses between local commands using this task's own measurements."""
from __future__ import annotations

import time
from collections import Counter, defaultdict
from datetime import datetime

from .timing_html import _duration as fmt


def _between(before, after):
    if before == "看图预览" and after == before:
        return "预览图交给智能体 → 收回分镜选择"
    if before == "准备看图复核" and after == "并入复核":
        return "发出逐镜图片 → 收回复核结果"
    if before.startswith("复刻") and after.startswith("复刻"):
        return "上次方案 → 再次编排"
    return before + " → " + after


def _partition(lo, hi, events):
    """Cover only this gap. A phase describes context, not a second billable interval."""
    edges = defaultdict(list)
    edges[lo] = []
    edges[hi] = []
    for row in events:
        a, z = max(lo, row["start"]), min(hi, row["stop"])
        if z > a:
            for t, n in ((a, 1), (z, -1)):
                edges[t].append((row["kind"] == "phase", row["name"], n))
    active, phases, totals = Counter(), Counter(), Counter()
    prev = lo
    for t in sorted(edges):
        if t > prev:
            if len(active) > 1:
                label = "智能体多项操作并行"
            elif active:
                label = next(iter(active))
            elif len(phases) == 1:
                label = next(iter(phases)) + "（仅知阶段）"
            else:
                label = "缺少操作记录"
            totals[label] += t - prev
        for is_phase, name, n in edges[t]:
            pool = phases if is_phase else active
            pool[name] += n
            if not pool[name]:
                del pool[name]
        prev = t
    return totals


def _agent(data, rows, epoch):
    events = []
    for r in rows:
        if r["stop"] < epoch or r["start"] > epoch + data["elapsed_s"]:
            continue
        events.append(dict(r, start=max(0., r["start"] - epoch),
                           stop=min(data["elapsed_s"], r["stop"] - epoch)))
    gaps, totals = [], Counter()
    prior = ""
    right = 0
    for run in data["runs"]:
        end = run["start_s"]
        if run["gap_s"] > 0:
            start = end - run["gap_s"]
            parts = _partition(start, end, events)
            totals.update(parts)
            gaps.append(dict(name=_between(prior, run["name"]), start_s=start,
                             seconds=run["gap_s"], parts=[dict(name=k, seconds=v) for k, v in parts.most_common()]))
        if end + run["seconds"] >= right:
            right, prior = end + run["seconds"], run["name"]
    if gaps:
        data["gaps"] = sorted(gaps, key=lambda r: -r["seconds"])
        whole = data["gaps"][0]
        data["facts"]["最长交接"] = f"{whole['name']} · {fmt(whole['seconds'])}"
        data["metrics"]["unknown_gap_s"] = round(totals["缺少操作记录"], 6)
        if events:
            # Replace one entry with its disjoint parts, never count the same time twice.
            dist = [x for x in data["distribution"] if x["name"] != "运行间隔"]
            dist.extend({"name": k, "seconds": round(v, 6)} for k, v in totals.items() if v > 0)
            data["distribution"] = sorted(dist, key=lambda x: -x["seconds"])
    if not events:
        if gaps:
            data["checks"].append(dict(name="智能体记录", level="na", status="仅有交接时间",
                detail="未收到本任务的工具或模型记录。可定位到两步之间，无法确认该时段都在等待什么。"))
        return
    data["agent_events"] = [
        dict(name=e["name"], source=e["source"], kind=e["kind"], start_s=e["start"],
             seconds=e["stop"] - e["start"], status=e["status"], http_status=e.get("http_status"))
        for e in events]
    models = [e for e in events if e["kind"] == "model"]
    tools = sum(e["kind"] == "tool" for e in events)
    limited = sum(e.get("http_status") == 429 for e in models)
    errors = sum(e["status"] == "error" for e in models)
    retry = sum(e["kind"] == "retry" for e in events)
    data["metrics"].update(agent_requests=len(models), agent_429=limited, agent_retries=retry)
    detail = f"收到 {len(models)} 条模型记录、{tools} 条工具记录、{retry} 条重试记录。"
    if not models:
        detail += "未记录到智能体的模型请求，无法排除服务排队或限流。"
    else:
        detail += "请求时长含网络和服务处理。只有响应头的记录不含后续内容接收。"
    data["checks"].append(dict(name="智能体记录", level="warn" if errors else ("ok" if models else "na"),
        status=f"{errors} 次请求失败" if errors else ("有请求记录" if models else "无请求明细"), detail=detail))
    if models:
        # Direct API and host telemetry may describe the same request.
        # Retain the two counts separately and never report an all-clear
        # in one row while showing a recorded 429 in another.
        for c in data["checks"]:
            if c["name"] == "接口限流":
                if limited:
                    direct = data["metrics"].get("http_429", 0)
                    counts = f"智能体记录到 {limited} 次 HTTP 429。"
                    if direct:
                        counts += f"程序另有 {direct} 次 429 记录，两处记录可能重合。"
                    c.update(level="bad", status="收到 429",
                             detail=counts + "请核对服务额度、请求频率和共用账户的并发限制。")
                elif c["level"] == "na":
                    c.update(status="未记录到 429", detail="部分客户端不提供响应码，无法据此排除限流。")
            elif c["name"] == "模型接口" and c["level"] == "na":
                c.update(level="warn" if errors else "ok", status="有智能体请求",
                         detail=f"智能体记录到 {len(models)} 次请求，其中 {errors} 次未完成。详见模型与工具明细。")
            elif c["name"] == "多窗口并发" and limited and (data["metrics"].get("active_tasks") or 0) > 1:
                count = data["metrics"]["active_tasks"]
                c.update(level="warn", status="建议排查",
                         detail=f"同一位置最多有 {count} 个近期活跃任务，智能体也收到限流响应。先只开一个窗口对照，核实是否共用额度。")
    for e in events:
        if e["status"] != "ok" or (e.get("http_status") or 0) >= 400:
            label = "已取消" if e["status"] == "cancelled" else "失败"
            if e.get("http_status"):
                label += f" · HTTP {e['http_status']}"
            data["issues"].append(f"开始后 {fmt(e['start'])} · {e['name']} · {label}")


def enrich(data, out, epoch):
    """Optional logs may be absent or interrupted. Never lose the basic report."""
    try:
        from .agent_events import read_events
        events = read_events(out)
    except Exception:
        events = []
    # A failed handoff may be the very last operation. Bound it by a paired stop
    # event, never by the time somebody later reopens or shares the report.
    last = epoch + data["elapsed_s"]
    now = time.time()
    tail = max((e for e in events if e["kind"] == "phase" and epoch <= e["start"]
                and last < e["stop"] <= now), key=lambda e: e["stop"], default=None)
    if tail and data["status"] not in ("出错", "已中断", "运行中或中途停止"):
        elapsed = round(tail["stop"] - epoch, 6)
        data["runs"].append(dict(name=tail["name"] + "结束", start_s=elapsed, seconds=0,
                                 status="出错" if tail["status"] == "error" else "已完成",
                                 gap_s=max(0., elapsed - data["elapsed_s"])))
        data["elapsed_s"] = elapsed
        data["gap_s"] = round(elapsed - data["active_s"], 6)
        data["updated"] = datetime.fromtimestamp(tail["stop"]).strftime("%Y-%m-%d %H:%M:%S")
        if tail["status"] == "error":
            data["status"] = "出错"
            data["progress"]["current"] = tail["name"]
            data["findings"] = [f"智能体在「{tail['name']}」阶段报错。可查看下方已记录的请求和工具用时。"]
    _agent(data, events, epoch)
    try:
        from .network_watch import summarize
        net = summarize(out, start=epoch, end=epoch + data["elapsed_s"])
    except Exception:
        net = {}
    if net:
        data["facts"].update(net["facts"])
        data["metrics"]["network_samples"] = net["samples"]
        measured = {x["name"] for x in net["checks"]}
        data["checks"] = [x for x in data["checks"] if x["name"] not in measured or x["level"] != "na"]
        for check in data["checks"]:
            if check["name"] == "本地网络":
                check["name"] = "实际请求连接"
        data["checks"].extend(net["checks"])
    else:
        data["facts"]["网络采样"] = "本次没有可用样本，无法判断线路质量"
    if data["status"] == "已完成":
        for check in sorted(data["checks"], key=lambda c: c["level"] != "bad"):
            if check["level"] == "bad" or (check["level"] == "warn" and check["name"] in
                                             {"本地网络", "代理入口", "模型服务入口", "智能体记录"}):
                data["findings"].insert(0, check["name"] + " · " + check["detail"])
                break
