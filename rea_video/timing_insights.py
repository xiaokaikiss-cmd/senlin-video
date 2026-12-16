"""Interpret only measured intervals and explicit events. No probes or model calls."""
from __future__ import annotations

from collections import Counter, defaultdict
from statistics import median

from .timing_html import _duration as duration

# Use the most specific active span in each thread. Waiting for a parallel
# worker contributes no extra time. Independent kinds of work can overlap.
_KINDS = {"api": "模型接口", "response": "模型接口", "backoff": "重试与轮询等待",
          "download": "资源下载", "queue": "等待调用名额", "external": "外部模型程序",
          "local": "本机处理", "setup": "启动与配置", "report": "复刻方案与导出",
          "model": "模型调用前后处理", "wait": "等待并行任务"}


def distribution(runs, spans):
    """Split wall time into disjoint parts, even for parallel commands and nested events."""
    edges = defaultdict(list)
    for row in runs:
        edges[row["start_s"]].append((1, None))
        edges[row["start_s"] + row["seconds"]].append((-1, None))
    for span in spans:
        if span["stop"] > span["start"]:
            edges[span["start"]].append((1, span))
            edges[span["stop"]].append((-1, span))
    totals = Counter()
    leaves, children, active = Counter(), Counter(), {}
    prev = commands = 0
    for t in sorted(edges):
        kinds = {kind for kind, count in leaves.items() if count}
        if len(kinds) > 1:
            kinds.discard("等待并行任务")
        if not commands:
            category = "运行间隔"
        elif not kinds:
            category = "程序其他用时"
        elif len(kinds) > 1:
            category = "多类工作同时进行"
        else:
            category = next(iter(kinds))
        totals[category] += t - prev
        prev = t
        for direction, s in edges[t]:
            if s is None:
                commands += direction
                continue
            ident = s["run"], s["seq"]
            parent = s["run"], s.get("parent")
            kind = _KINDS.get(s["group"], "程序其他用时")
            if direction == 1:
                active[ident] = kind
            else:
                active.pop(ident, None)
            if not children[ident]:
                leaves[kind] += direction
            children[parent] += direction
            if parent in active and children[parent] == (1 if direction > 0 else 0):
                leaves[active[parent]] -= direction
    return [dict(name=k, seconds=round(v, 6)) for k, v in totals.most_common() if round(v, 6) > 0]


def progress(data, spans, notes):
    latest = len(data["runs"]) - 1
    active = [s for s in spans if s.get("unfinished") and s["run"] == latest]
    active.sort(key=lambda s: (s["group"] != "wait", s["start"]))
    counts = []
    total = next((n["shots"] for n in reversed(notes) if n["group"] == "result" and "shots" in n), None)
    if total:
        done = sum(s["name"] == "单镜头分析" and not s.get("unfinished") and not s.get("error")
                   for s in spans)
        counts.append(dict(name="本机镜头分析", done=done, total=total, unit="镜"))
    model = next((n for n in reversed(notes) if n["group"] == "progress" and n.get("total")), None)
    if model:
        counts.append(dict(name="模型任务已结束", done=model["done"], total=model["total"], unit="项"))
    current = data["runs"][-1]["name"]
    if data["status"] in ("等待看图", "等待听音"):
        handoff = next((n for n in reversed(notes) if n["group"] == "handoff"), {})
        current = handoff.get("name", "等待看图")
        if handoff.get("pending"):
            current += f' · {handoff["pending"]} 镜待复核'
    elif active:
        current = active[-1]["name"]
        if "shot" in active[-1]:
            current += f' · 镜头 {active[-1]["shot"]}'
        if active[-1]["group"] == "api":
            current += " · 正在接收回复" if active[-1].get("has_response") else " · 等待接口响应"
    data["progress"] = dict(current=current, counts=counts,
                            ongoing_s=active[-1]["duration_s"] if active else None)


def _peak(intervals):
    value = peak = 0
    for _, delta in sorted((t, direction) for s in intervals if s["stop"] > s["start"]
                           for t, direction in ((s["start"], 1), (s["stop"], -1))):
        value += delta
        peak = max(peak, value)
    return peak


def assess(data, samples, spans, notes):
    """Keep evidence separate from suggested checks. Never infer a VPN from a proxy."""
    metrics, facts = data["metrics"], data["facts"]
    checks = data["checks"] = []
    def add(name, level, status, detail):
        checks.append(dict(name=name, level=level, status=status, detail=detail))

    def values(key):
        return [s[key] for s in samples if key in s]

    api = [s for s in spans if s["group"] == "api"]
    downloads = [s for s in spans if s["group"] == "download"]
    network = api + downloads
    errors = {s.get("error") for s in spans + notes + samples}
    codes = Counter(s.get("http_status") for s in api if s.get("error") == "http")
    limited = codes[429]
    slow = sum(s.get("error") == "timeout" for s in api)
    net_errors = Counter(s["error"] for s in network if s.get("error") in
                         {"timeout", "connection", "refused", "unreachable", "dns", "tls"})
    peak = _peak(api)
    tasks = max(values("active_tasks"), default=None)
    cpu = values("system_cpu_pct")
    available = values("available_mb")
    disk = values("disk_mb")
    metrics.update(http_429=limited, api_timeouts=slow, peak_requests=peak, active_tasks=tasks,
                   cpu_peak=max(cpu, default=None), min_ram_mb=min(available, default=None),
                   min_disk_mb=min(disk, default=None))
    if cpu:
        facts["整机 CPU（区间平均值）"] = f"最高 {max(cpu):g}% · 共 {len(cpu)} 段"
    if disk:
        facts["输出盘最低可用空间"] = f"{min(disk)/1024:.2f} GiB"
    if tasks:
        facts["同级目录近期活跃任务"] = f"最多观察到 {tasks} 份，含本次"
    if peak:
        facts["本任务接口同时请求"] = f"最高 {peak} 个"
    for key, label in (("io_read_bytes", "读取"), ("io_write_bytes", "写入")):
        if values(key):
            per_run = {}
            for s in samples:
                if key in s:
                    per_run[s["run"]] = s[key]
            facts[f"主程序{label}请求量（含非磁盘）"] = f"{sum(per_run.values())/1048576:.2f} MiB"
    for key, label in (("pre_response_s", "发出请求至响应或失败"), ("read_s", "读取回复")):
        values_s = [e[key] for e in api if key in e]
        if values_s:
            facts[f"单次{label}（中位数）"] = duration(median(values_s))

    if limited:
        add("接口限流", "bad", "收到 429", f"模型接口返回 {limited} 次 429。先查额度、请求频率和共享账户的并发限制。")
    elif api:
        add("接口限流", "ok", "未见 429", "本次记录的模型请求中没有 429。")
    else:
        add("接口限流", "na", "无记录", "程序没有直接请求模型，无法查看智能体内部的限流情况。")
    if api:
        amount = f"{len(api)} 次请求，共覆盖 {duration(metrics['api_s'])}。"
        if codes[401] or codes[403] or codes[407]:
            add("模型接口", "bad", "授权被拒", amount + "核对模型或代理的访问权限和密钥配置，不要分享密钥。")
        elif any(code >= 500 for code in codes):
            add("模型接口", "bad", "服务端报错", amount + "接口返回 5xx，检查服务商或中转服务的状态。")
        elif slow:
            add("模型接口", "warn", "请求超时", amount + f"其中 {slow} 次超时，网络传输和服务排队都可能造成超时。")
        elif any(s.get("error") for s in api):
            add("模型接口", "warn", "有失败记录", amount + "查看下方异常，核对服务商记录及后续重试。")
        elif any(s.get("unfinished") for s in api):
            add("模型接口", "na", "等待结果", amount + "有请求尚未记录结束。")
        else:
            add("模型接口", "ok", "未见请求错误", amount + "用时包括上传、服务处理和接收，无法单独计算 AI 推理。")
    else:
        add("模型接口", "na", "无直接请求", "外部程序或智能体自己调用模型时，内部请求不可见。")
    if tasks and tasks > 1:
        add("多窗口并发", "warn" if limited or slow else "na",
            "建议排查" if limited or slow else "有并行迹象",
            f"同一输出位置最多观察到 {tasks} 个近期活跃任务，含本次。"
            + ("先只开一个窗口对照，再查共用额度。" if limited or slow else "不能据此认定其他窗口拖慢了分析。"))
    else:
        evidence = f"本任务内最多 {peak} 个请求同时进行，单个窗口也能发出多个请求。" if peak > 1 else ""
        add("多窗口并发", "na", "证据不足", evidence + "无法确认有其他窗口同时运行。")
    if net_errors:
        msg = "、".join(f"{label} {net_errors[key]} 次" for key, label in
                       (("timeout", "超时"), ("connection", "连接中断"), ("refused", "连接被拒"),
                        ("unreachable", "网络不可达"), ("dns", "域名解析失败"), ("tls", "证书或加密异常")) if net_errors[key])
        add("本地网络", "warn", "需核对", msg + "。保持接口和线路设置不变，换一个本地网络对照。")
    else:
        add("本地网络", "na", "未测网速", "未见直接的连接错误，不能据此判断带宽。" if network else "没有可用于判断的网络请求。")
    proxy = any(n.get("proxy") for n in notes)
    add("VPN 线路", "na", "证据不足", ("检测到代理设置。" if proxy else "") +
        "程序看不到实际线路。需要验证时，保持本地网络不变，只切换线路做对照。")
    if cpu:
        high = sum(v >= 90 for v in cpu)
        detail = f"共采样 {len(cpu)} 段，整机 CPU 的区间平均占用最高为 {max(cpu):g}%。"
        add("电脑 CPU", "warn" if high else "ok", "占用较高" if high else "未见高占用",
            detail + ("请检查同期其他程序的占用。" if high else "区间平均值可能漏掉短时峰值。"))
    else:
        add("电脑 CPU", "na", "采样不足", "没有可用的整机 CPU 占用记录。")
    if "memory" in errors:
        add("可用内存", "bad", "分配失败", "出现内存分配错误，检查可用内存及并行任务数。")
    elif available:
        low = min(available) < 1024
        add("可用内存", "warn" if low else "ok", "余量较少" if low else "未见明显不足",
            f"采样时最低剩余 {min(available)/1024:.2f} GiB。" + ("可关闭空闲程序后复测。" if low else ""))
    else:
        add("可用内存", "na", "采样不足", "系统未提供可用内存信息。")
    if "disk" in errors:
        add("磁盘空间", "bad", "空间不足", "程序收到磁盘写满错误，检查输出盘和临时目录所在盘。")
    elif disk:
        add("磁盘空间", "warn" if min(disk) < 1024 else "ok",
            "余量较少" if min(disk) < 1024 else "未见写满",
            f"输出盘最低剩余 {min(disk)/1024:.2f} GiB。剩余空间无法说明读写速度。")
    else:
        add("磁盘空间", "na", "采样不足", "没有输出盘的剩余空间记录。")
    checks.sort(key=lambda row: ("bad", "warn", "ok", "na").index(row["level"]))
