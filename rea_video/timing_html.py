"""Self-contained, printable timing report. Opening the file requires no network or scripts."""
from __future__ import annotations

from html import escape

from . import PROJECT_NAME


def _text(value) -> str:
    return escape(str(value), quote=True)


def _duration(seconds: float) -> str:
    if 0 < seconds < 0.001:
        return "不足 1 毫秒"
    if 0 < seconds < 1:
        return f"{round(seconds * 1000)} 毫秒"
    if round(seconds, 2) < 60:
        return f"{round(seconds, 2):g} 秒"
    hours, rest = divmod(round(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    return (f"{hours} 小时 " if hours else "") + f"{minutes} 分 {secs} 秒"


def _bar(seconds: float, scale: float, start: float = 0) -> str:
    offset = min(100, max(0, start / scale * 100)) if scale else 0
    width = min(100 - offset, max(0, seconds / scale * 100)) if scale else 0
    return (f'<div class="track" aria-hidden="true"><i style="margin-left:{offset:.5f}%;'
            f'width:{width:.5f}%"></i></div>')


def _step(step: dict, longest: float) -> str:
    errors = f'<em>出错 {_text(step["errors"])} 次</em>' if step["errors"] else ""
    return (f'<li><div><b>{_text("逐镜本机分析" if step["name"] == "单镜头分析" else step["name"])}</b> <small>{_text(step["group"])}</small></div>'
            f'<div class="sub">{_text(step["count"])} 次 · 单次最长 {_duration(step["max_s"])} {errors}</div>'
            f'{_bar(step["seconds"], longest)}<strong>{_duration(step["seconds"])}</strong></li>')


def _run(run: dict, elapsed: float) -> str:
    gap = f' · 此前间隔 {_duration(run["gap_s"])}' if run["gap_s"] else ""
    start = f'开始后 {_duration(run["start_s"])}' if run["start_s"] else "起点"
    return (f'<li><div><b>{_text(run["name"])}</b> <small>{_text(run["status"])}</small></div>'
            f'<div class="sub">{start}{gap}</div>'
            f'{_bar(run["seconds"], elapsed, run["start_s"])}<strong>{_duration(run["seconds"])}</strong></li>')


def _messages(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{_text(item)}</li>" for item in items) + "</ul>"


def _shots(rows):
    if not rows:
        return ""
    longest = max(x["seconds"] for x in rows)
    items = "".join(f'<li><b>镜头 {_text(x["shot"])} · {_text(x.get("state",""))}</b>{_bar(x["seconds"], longest)}'
                    f'<strong>{_duration(x["seconds"])}</strong></li>' for x in rows)
    return f'<details class="shots"><summary>逐镜查看本机分析耗时（{len(rows)} 镜）</summary><ol>{items}</ol></details>'


# Inline version of docs/brand/mark.svg so the report can travel on its own.
_MARK = """<svg viewBox="0 0 80 80" aria-hidden="true" fill="#6644d8">
<path d="M19 16h34a8 8 0 0 1 8 8v30" fill="none" stroke="#6644d8" stroke-width="6" stroke-linecap="round"/>
<path d="M13 27h39a8 8 0 0 1 8 8v26H21a8 8 0 0 1-8-8V27Z M64 49l10 12H64Z"/>
<g fill="white"><rect x="25" y="37" width="7" height="14" rx="3.5"/><rect x="43" y="37" width="7" height="14" rx="3.5"/></g></svg>"""


def _progress(data):
    p = data["progress"]
    counts = ""
    for row in p["counts"]:
        caption = f'{row["done"]} / {row["total"]} {row["unit"]}'
        counts += (f'<div><div class="pair">{_text(row["name"])}<b>{_text(caption)}</b></div>'
                   f'{_bar(row["done"], row["total"])}</div>')
    label = {"已完成": "最后完成", "出错": "出错位置", "已中断": "中断位置",
             "等待看图": "等待操作"}.get(data["status"], "记录到的步骤")
    extra = f' · {_duration(p["ongoing_s"])}' if p["ongoing_s"] is not None else ""
    detail = '<p>一项模型任务可能检查多个镜头或整片，结束数量包含失败项。</p>' if len(p["counts"]) > 1 else ""
    return (f'<div class="progress count{len(p["counts"])}"><div>{label}<b>{_text(p["current"])}{extra}</b></div>'
            f'{counts}</div>{detail}')


def _parts(data):
    elapsed = data["elapsed_s"]
    if not elapsed:
        return ""
    plot, legend = [], []
    for i, row in enumerate(data["distribution"]):
        pct = 100 * row["seconds"] / elapsed
        percent = f"{pct:.1f}%" if pct >= .1 else "&lt;0.1%"
        color = f'var(--c{i % 10})'
        plot.append(f'<i style="background:{color};width:{pct:.6f}%"></i>')
        legend.append(f'<div><i style="background:{color}"></i>{_text(row["name"])}'
                      f'<b>{_duration(row["seconds"])}</b><span>{percent}</span></div>')
    return (f'<section><h2>时间花在哪</h2><p>同时进行的工作只计算一次。不同类别重叠的时间单独列出。</p>'
            f'<div class="stack" aria-hidden="true">{"".join(plot)}</div>'
            f'<div class="legend">{"".join(legend)}</div></section>')


def _checks(data):
    rows = "".join(
        f'<div><b>{_text(row["name"])}</b><small class="{_text(row["level"])}">{_text(row["status"])}</small>'
        f'<span>{_text(row["detail"])}</span></div>' for row in data["checks"])
    return f'<section><h2>逐项排查</h2><div class="checks">{rows}</div></section>'


def _requests(data):
    if not data["requests"]:
        return ""
    def d(s):
        return _duration(s) if s is not None else "—"
    rows = "".join(
        f'<tr><td>{_text(row["name"])}</td><td>+{d(row["start_s"])}</td>'
        f'<td>{d(row["waiting"])}</td><td>{d(row["read"])}</td><td>{d(row["seconds"])}</td>'
        f'<td>{_text(row["outcome"])}</td></tr>' for row in data["requests"])
    return f"""<details><summary>接口、下载与外部程序 · {len(data["requests"])} 条</summary>
<p>响应前包含连接、上传、排队和服务处理，失败时记录到出错为止。接收下载内容也包括写入本机。
未能拆分的时间显示为「—」。同时发出的请求不能相加。</p>
<div class="scroll"><table><thead><tr><th>步骤</th><th>开始</th><th>响应前</th><th>接收</th><th>整个过程</th>
<th>结果</th></tr></thead><tbody>{rows}</tbody></table></div></details>"""


def _handoffs(data):
    if not data.get("gaps"):
        return ""
    rows = []
    for gap in data["gaps"]:
        labels = " · ".join(f'{_text(p["name"])} {_duration(p["seconds"])}' for p in gap["parts"])
        rows.append(f'<tr><td>{_text(gap["name"])}</td><td>{_duration(gap["seconds"])}</td><td>{labels}</td></tr>')
    events = []
    for e in data.get("agent_events", []):
        result = {"error": "失败", "ok": "完成", "cancelled": "取消"}.get(e["status"], "未知")
        if e.get("http_status"):
            result += f' · HTTP {_text(e["http_status"])}'
        events.append(f'<tr><td>+{_duration(e["start_s"])}</td><td>{_text(e["name"])}</td>'
                      f'<td>{_text(e["source"])}</td><td>{_duration(e["seconds"])}</td><td>{result}</td></tr>')
    table = ""
    if events:
        table = (f'<details><summary>阶段、模型与工具明细 · {len(events)} 条</summary>'
                 '<p>阶段内可能包含多次请求和并行操作，明细不能相加。模型请求含传输和服务处理。</p>'
                 '<div class="scroll"><table><thead><tr><th>开始</th><th>操作</th><th>记录来源</th>'
                 '<th>用时</th><th>结果</th></tr></thead><tbody>' + "".join(events) + '</tbody></table></div></details>')
    return ('<section><h2>两步之间在做什么</h2><p>按交接时长排列。仅知阶段时，无法进一步区分网络、模型和人工等待。'
            '每段只计算一次。</p><div class="scroll"><table><thead><tr><th>交接环节</th><th>用时</th>'
            '<th>实测明细</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>' + table + '</section>')


def render(data: dict) -> str:
    """Completed pages are inert. Only unfinished snapshots poll the same local file."""
    elapsed, steps = data["elapsed_s"], data["steps"]
    task = f'任务 {_text(data["task_id"])}' if data.get("task_id") else "自选目录"
    longest = max((s["seconds"] for s in steps), default=0)
    status = data["status"]
    polling = status in ("运行中或中途停止", "等待看图", "等待听音")
    refresh = '<meta http-equiv="refresh" content="15">' if polling else ""
    tip = ""
    if polling:
        tip = "本页每 15 秒刷新一次。" + ("等待智能体时，下一次运行后才有新记录。" if status in ("等待看图", "等待听音") else
                                      "若记录时间一直不变，请检查程序是否已退出。")
    state = {"已完成": "ok", "出错": "bad", "已中断": "bad"}.get(status, "warn")
    caption = "进度快照 · 未记录结束" if status == "运行中或中途停止" else status
    if data["issues"] and status == "已完成":
        state, caption = "warn", "已完成 · 有异常记录"
    issues = ""
    if data["issues"]:
        lines = _messages(data["issues"])
        if len(data["issues"]) == 1:
            issues = f'<aside><h3>异常与回退记录</h3>{lines}</aside>'
        else:
            issues = (f'<aside><details><summary>异常与回退记录 · {len(data["issues"])} 条</summary>'
                      f'{lines}</details></aside>')
    ranking = "".join(_step(s, longest) for s in steps)
    timeline = "".join(_run(r, elapsed) for r in data["runs"])
    facts = "".join(f'<div><dt>{_text(k)}</dt><dd>{_text(v)}</dd></div>' for k, v in data["facts"].items())
    findings = data["findings"]
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width,initial-scale=1">{refresh}
<title>{_text(PROJECT_NAME)} · 耗时诊断 · {task}</title><style>{_CSS}</style></head>
<body><main>
<header><h1>{_MARK}{_text(PROJECT_NAME)} <span>耗时诊断</span></h1><div class="id">{task}</div></header>
<section class="hero">
<div class="pair"><small class="{state}">{_text(caption)}</small><span>记录至 {_text(data["updated"])}</span></div>
<div class="stats">
<div>总耗时<b>{_duration(elapsed)}</b></div>
<div>程序运行<b>{_duration(data["active_s"])}</b></div>
<div>程序外用时<b>{_duration(data["gap_s"])}</b></div>
</div>{_progress(data)}
{f'<p class="live">{tip}</p>' if tip else ""}
<div class="finding"><h2>{_text(findings[0])}</h2>{_messages(findings[1:]) if len(findings)>1 else ""}</div>
{issues}</section>
{_parts(data)}{_checks(data)}{_handoffs(data)}
<section><h2>每一步用了多久</h2>
<p>同一步骤重叠时只算一次。大步骤包含子步骤，下列用时不能相加。</p>
{_requests(data)}{_shots(data.get("shots"))}
<details open><summary>按用时排序 · {len(steps)} 种步骤</summary>
<ol>{ranking}</ol>{"" if steps else "<p>还没有记录到步骤用时。</p>"}</details></section>
<section class="timeline"><h2>运行时间线</h2>
<p>开始于 {_text(data["started"])}。空白间隔可能包含智能体看图、排队或等待操作。</p>
<ol>{timeline}</ol></section>
<section><details><summary>运行环境和任务信息</summary><dl>{facts}</dl></details></section>
<footer>本机生成 · 仅包含程序可见的记录 · 组内排查可单独分享这份网页</footer>
</main></body></html>"""


_CSS = """
:root{--ink:#1c2039;--soft:#59627a;--line:#e4e6f0;--accent:#5940c8;--teal:#087a72;--red:#a33036;
--c0:#6649d7;--c1:#14998f;--c2:#5a92e4;--c3:#ed9f43;--c4:#dc6878;--c5:#9b76d8;--c6:#92aaa8;--c7:#506085;--c8:#b68353;--c9:#4581a4}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:#f5f6fb;font:15px/1.6 system-ui,"PingFang SC","Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
main{max-width:1010px;margin:auto;padding:28px}header,h1,.pair{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header,.pair{justify-content:space-between}h1,h2,h3,p,ul,ol,dd{margin:0}h1{letter-spacing:-.035em;font-size:23px}svg{width:38px;height:38px}
h1 span{padding-left:14px;border-left:1px solid #c1cbdb;letter-spacing:0;font-size:17px}
footer,p,.sub,dt,.stats,.pair,.progress,.id{color:var(--soft);font-size:13px}
.id{font:600 13px/1.6 system-ui;letter-spacing:.04em}
section{margin-top:17px;padding:22px 26px;background:white;border:1px solid var(--line);border-radius:16px;box-shadow:0 2px 5px #19204e03}
.hero{border-top:4px solid var(--accent)}.stats,.progress{display:grid;grid-template-columns:1.2fr 1fr 1fr;align-items:center;gap:20px}
.stats{border-bottom:1px solid var(--line);padding:17px 0;margin-bottom:16px}
.stats b,.progress>div>b{display:block;color:var(--ink);margin-top:4px}.stats b{font-size:22px;line-height:1.35}
.stats div:first-child b{font-size:clamp(25px,3vw,32px);color:var(--accent);letter-spacing:-.03em}
.progress{margin-bottom:9px}.progress.count0{display:block}.progress.count1{grid-template-columns:1.2fr 2fr}.progress b{color:var(--ink);font-size:14px}.progress .track{margin-top:8px;height:6px}.progress i{background:var(--teal)}
small{font-size:12px;display:inline-block;color:var(--soft);background:#eef1f7;padding:3px 9px;border-radius:6px;font-weight:600}
.ok{color:#096558;background:#e0f6f0}.warn,.live{color:#8a5003;background:#fff2d9}.bad,aside{background:#fff1f1;color:var(--red)}
.hero>.pair small:before,.checks small:before{content:"";display:inline-block;border-radius:50%;height:6px;width:6px;background:currentColor;margin:0 6px 2px 0}
.finding,.live,aside{padding:13px 16px;border-radius:10px;margin-top:15px}.finding{background:#f4f2ff;color:#433588}
h2{font-size:18px;line-height:1.55}aside summary{color:var(--red)}h3,.finding h2{font-size:16px}ul{padding-left:1.3em;font-size:14px}ul li{margin-top:4px}
.stack{display:flex;overflow:hidden;border-radius:6px;height:14px;margin:18px 0 10px;gap:2px}
.legend{display:grid;grid-template-columns:1fr 1fr;column-gap:36px}
.legend>div{display:grid;grid-template-columns:10px 1fr auto 54px;align-items:center;gap:8px;padding:6px 0;font-size:14px}
.legend i{width:9px;height:9px;border-radius:3px}.legend span{text-align:right;font-size:13px;color:var(--soft)}
.checks{margin-top:12px}.checks>div{display:grid;grid-template-columns:100px 134px 1fr;align-items:center;gap:12px;border-top:1px solid var(--line);padding:11px 0;font-size:14px}
.checks small{justify-self:start}.checks span{color:#454f65}.checks>div:last-child{padding-bottom:0}
p{margin-top:6px}ol{list-style:none;padding:0;margin-top:14px}ol li{display:grid;grid-template-columns:1.12fr 1fr 1.2fr minmax(7em,auto);align-items:center;gap:14px;border-top:1px solid var(--line);padding:11px 0;font-size:14px}
ol li:last-child{padding-bottom:0}strong{text-align:right}em{color:var(--red);font-style:normal;display:inline-block}
.track{background:#eeedf6;overflow:hidden;border-radius:4px;height:8px}.track i{display:block;background:var(--c0);height:100%;border-radius:4px}
.timeline .track i{background:var(--teal)}dl{display:grid;grid-template-columns:1fr 1fr;gap:0 32px;margin:12px 0 0}
details:not(:first-child){margin-top:17px}summary{color:var(--accent);cursor:pointer;font-size:14px;font-weight:600}.shots ol li{grid-template-columns:1fr 3fr minmax(7em,auto)}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:13px;margin-top:12px}td,th{padding:8px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--soft);background:#f6f7fa}
dl div{display:grid;grid-template-columns:1fr 2fr;gap:10px;padding:9px 0;border-top:1px solid var(--line)}
dd{text-align:right;font-size:14px;font-weight:600}footer{text-align:center;padding:18px 0}
@media screen and (max-width:780px){main{padding:16px 12px}section{padding:16px;margin-top:12px}
.stats,.progress,.progress.count1{grid-template-columns:1fr 1fr;gap:12px;align-items:start}.stats div:first-child,.progress>div:first-child,.progress>div:nth-child(2):last-child{grid-column:1/-1}.stats b{font-size:17px}
.legend{display:block}.checks>div{grid-template-columns:1fr auto;gap:6px}.checks span{grid-column:1/-1}.hero>.pair{gap:6px}
ol li,.shots ol li{grid-template-columns:1fr auto;gap:4px 8px}strong{grid-area:1/2}.track,.sub{grid-column:1/-1}.track{margin-top:4px}dl{display:block}
h1{font-size:20px}h1 span{font-size:15px}.legend>div{font-size:13px;gap:5px}.id{padding-left:4px}.pair,.progress{font-size:12px}}
@media screen and (max-width:480px){.progress.count2{grid-template-columns:1fr}.progress .pair{gap:4px}.progress .track{margin-top:4px}}
@page{size:A4;margin:14mm}
@media print{*{print-color-adjust:exact;-webkit-print-color-adjust:exact}body{background:white;font-size:12px}
main{padding:0}section{padding:14px;margin-top:12px}li,dl div,.stats,.checks>div,.finding,tr{break-inside:avoid}h2,p{break-after:avoid}
ol li{padding:8px 0}.sub,dt,dd,p,footer,td,th{font-size:11px}.scroll{overflow:visible}table{white-space:normal}}
"""
