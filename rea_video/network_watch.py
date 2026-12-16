"""Short-lived, best-effort connection samples for one analysis directory.

Never fetch a URL or call an API. Only the OS default gateway, the configured
proxy, and a service explicitly selected for this task may be contacted.
Samples are independent of command timings and never extend a task's duration.
"""
from __future__ import annotations

import http.client
import ipaddress
import json
import math
import os
import re
import socket
import ssl
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from collections import Counter
from pathlib import Path
from statistics import median
from urllib.parse import urlsplit

from .util import _proxy_map

_INTERVAL = 30
_IDLE = 600  # expire only the sampler, never interrupt an analysis or a model request
_PHASE_IDLE = 1800  # from the latest confirmed event in a paired phase, including its start
_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_FILE = "samples.ndjson"
_LEASE = "watch"
_ERRORS = {"timeout": "超时", "dns": "域名解析失败", "tls": "加密握手失败", "connect": "无法连接",
           "tunnel": "代理通道未建立", "silent": "没有回包"}


def _port_only(raw):
    """Drop user info, paths, query strings and fragments before starting a child."""
    parsed = urlsplit(raw if "://" in raw else "http://" + raw)
    host = parsed.hostname
    if not host or not re.fullmatch(r"[a-zA-Z\d_:.\-]+", host):
        return ""
    if ":" in host:
        host = f"[{ipaddress.IPv6Address(host)}]"
    default = {"http": 80, "https": 443, "socks": 1080, "socks5": 1080, "socks5h": 1080}
    port = parsed.port or default.get(parsed.scheme)
    return f"{parsed.scheme}://{host}:{port}" if port and parsed.scheme in default else ""


def _child_env(origin):
    # In particular, don't inherit API keys, environment files or TLS debug logs.
    env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "SystemDrive", "LANG", "LC_ALL") if k in os.environ}
    if origin and "://" in origin:
        clean = _port_only(origin)
        if clean.startswith(("http://", "https://")):
            env["SENLIN_ORIGIN"] = clean
    proxies = urllib.request.getproxies_environment()
    for protocol in ("http", "https", "all"):
        raw = proxies.get(protocol)
        if raw:
            env[protocol + "_proxy"] = _port_only(raw) or "unsupported://"
            if "@" in raw:
                env["SENLIN_AUTH_PROXY"] = "1"
    if proxies.get("no"):
        # Pass the decision, not the user's list of private domains.
        host = urlsplit(env.get("SENLIN_ORIGIN", "")).hostname
        if host and urllib.request.proxy_bypass_environment(host, proxies):
            env["no_proxy"] = "*"
    return env


def _safe(folder):
    # Don't follow links to another task's timing files.
    return folder.resolve() == folder and not any(
        p.is_symlink() or (p.exists() and p.stat().st_nlink != 1)
        for p in (folder / _LEASE, folder / _FILE))


def _disabled():
    return ("PYTEST_CURRENT_TEST" in os.environ or
            os.getenv("SENLIN_NETWORK_WATCH", "").lower().strip() in ("off", "false", "no", "0"))


def _lease_fields(lease):
    if not lease.exists():
        return None
    fields = lease.read_text("ascii").split()
    if len(fields) != 2 or not re.fullmatch("[0-9a-f]{32}", fields[0]):
        raise ValueError("Unrecognized sampler lease")
    return fields[0], float(fields[1])


def _fresh(folder, token, now):
    if abs(now - (folder / _LEASE).stat().st_mtime) < _IDLE:
        return True
    # The host can spend much longer than one CLI heartbeat interval on a
    # single response. Its phase marker belongs to this *specific* worker.
    # Neither a stale marker from another run nor a late event after delivery
    # can create a lease or start a process.
    phase = folder.parent / "agent" / "active.json"
    try:
        if phase.resolve() != phase or not phase.is_file():
            return False
        info = phase.stat()
        if info.st_nlink != 1 or abs(now - info.st_mtime) >= _PHASE_IDLE:
            return False
        row = json.loads(phase.read_bytes())
        return isinstance(row, dict) and row.get("watch") == token
    except (OSError, ValueError, RuntimeError, RecursionError):
        return False


def phase_lease(out: Path, expected=None) -> dict:
    """Extend only an existing, active lease at a phase boundary. Never launch."""
    try:
        folder = Path(out).resolve() / "timing" / "network"
        if _disabled() or not _safe(folder):
            return {}
        lease = folder / _LEASE
        existing = _lease_fields(lease)
        if not existing or (expected is not None and existing[0] != expected):
            return {}
        if _fresh(folder, existing[0], time.time()):
            os.utime(lease)
            return {"watch": existing[0], "watch_idle": _PHASE_IDLE}
    except (OSError, ValueError, RuntimeError):
        pass
    return {}


def touch(out: Path, *, finish=False, model_used=False, origin=None):
    """Start or renew one task's sampler. Call finish on final delivery or failure.

    The launcher passes a fresh task-specific token. An old worker that loses
    its lease cannot write another sample or restart itself. No PID signalling.
    """
    try:
        folder = Path(out).resolve() / "timing" / "network"
        if not _safe(folder):
            return
        lease = folder / _LEASE
        previous = _lease_fields(lease)
        if finish or _disabled():
            if previous:
                lease.unlink(missing_ok=True)
            return
        folder.mkdir(parents=True, exist_ok=True)
        if model_used and not origin:
            origin = os.getenv("REA_VLM_BASE_URL", "")
        now = time.time()
        log = folder / _FILE
        if (previous and not origin and _fresh(folder, previous[0], now) and
                abs(now - max(previous[1], log.stat().st_mtime if log.exists() else 0)) < 3 * _INTERVAL):
            os.utime(lease)
            return
        env = _child_env(origin)
        token = uuid.uuid4().hex
        # Atomic so a simultaneous command cannot read a partial lease.
        tmp = folder / (token + ".tmp")
        with tmp.open("x", encoding="ascii") as f:
            f.write(f"{token} {now}")
        try:
            tmp.replace(lease)
        finally:
            tmp.unlink(missing_ok=True)
        code = ("import sys; sys.path.insert(0,sys.argv[1]); "
                "from rea_video.network_watch import _worker; _worker(sys.argv[2],sys.argv[3])")
        try:
            subprocess.Popen([sys.executable, "-I", "-S", "-c", code, str(Path(__file__).resolve().parents[1]),
                              str(folder), token], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=os.name != "nt", creationflags=_FLAGS)
        except OSError:
            if _active(folder, token):
                lease.unlink(missing_ok=True)
    except Exception:
        # A denied subprocess, read-only volume, or unsupported proxy must not block the task.
        return


def _active(folder, token):
    try:
        lease = folder / _LEASE
        return (_safe(folder) and (_lease_fields(lease) or ("",))[0] == token
                and _fresh(folder, token, time.time()))
    except (OSError, ValueError, RuntimeError):
        return False


def _run(tool, *args):
    if os.name == "nt":
        executable = Path(os.environ["SystemRoot"]) / "System32" / (tool + ".exe")
    else:
        executable = next(p / tool for p in map(Path, ("/sbin", "/usr/sbin", "/bin", "/usr/bin"))
                          if (p / tool).is_file())
    p = subprocess.run([str(executable), *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                       timeout=3, creationflags=_FLAGS, check=False)
    return p.returncode, p.stdout.decode("ascii", "ignore")


def _route():
    """Default IPv4 next hop and adapter for change detection only. Never logged."""
    if os.name == "nt":
        _, raw = _run("route", "print", "-4")
        rows = [line.split() for line in raw.splitlines()]
        # The two half-default routes are common on tunnel adapters, but not proof of a VPN.
        split = {p[0] for p in rows if len(p) == 5 and p[1] == "128.0.0.0"}
        routes = [(int(p[4]), p[2], p[3]) for p in rows if len(p) == 5 and p[0] == p[1] == "0.0.0.0"
                  and p[4].isdigit()]
        _, gateway, adapter = min(routes)
        hint = {"0.0.0.0", "128.0.0.0"} <= split
    elif sys.platform.startswith("linux"):
        entries = [line.split() for line in Path("/proc/net/route").read_text().splitlines()[1:]]
        _, gateway_hex, adapter = min((int(p[6]), p[2], p[0]) for p in entries if len(p) >= 8 and
                                       p[1] == p[7] == "00000000" and int(p[3], 16) & 1)
        gateway = socket.inet_ntoa(int(gateway_hex, 16).to_bytes(4, sys.byteorder))
        hint = adapter.startswith(("tun", "tap", "wg", "ppp"))
    elif sys.platform == "darwin":
        _, raw = _run("route", "-n", "get", "default")
        fields = dict(re.findall(r"^\s*(\w+):\s*(\S+)", raw, re.M))
        gateway, adapter = fields["gateway"], fields["interface"]
        hint = adapter.startswith(("utun", "ppp", "tun", "tap"))
    else:
        return None
    try:
        ip = ipaddress.IPv4Address(gateway)
        gateway = str(ip) if not (ip.is_multicast or ip.is_unspecified or ip.is_loopback or ip.is_reserved) else None
    except ValueError:  # e.g. Windows "On-link"
        gateway = None
    return gateway, adapter, hint


def _ping(gateway):
    flags = ("-4", "-n", "1", "-w", "1500") if os.name == "nt" else ("-n", "-c", "1")
    rc, output = _run("ping", *flags, gateway)
    if "ttl=" not in output.lower():
        return {"status": "silent" if rc in (0, 1) else "unavailable"}
    # Handles English and Chinese Windows including the '<1ms' form.
    match = re.search(r"([=<])\s*(\d+(?:[.,]\d+)?)\s*ms\b", output, re.I)
    if not match:
        return {"status": "ok"}
    return {"status": "ok", "ms": float(match[2].replace(",", "."))}


def _probe(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except (TimeoutError, subprocess.TimeoutExpired):
        err = "timeout"
    except socket.gaierror:
        err = "dns"
    except ssl.SSLError:
        err = "tls"
    except (PermissionError, FileNotFoundError):
        err = "unavailable"
    except (OSError, http.client.HTTPException):
        err = "connect"
    except Exception:
        err = "unavailable"
    return {"status": err}


def _connect(target, via=None, *, tls=False):
    """TCP or TLS handshake only. A proxy failure must never fall back to direct."""
    start = time.monotonic()
    endpoint = via or target
    conn = http.client.HTTPConnection(endpoint.hostname, endpoint.port, timeout=2)
    try:
        if via:
            conn.set_tunnel(target.hostname, target.port)
        try:
            conn.connect()
        except OSError:
            if via:
                return {"status": "tunnel"}
            raise
        if tls:
            with ssl.create_default_context().wrap_socket(conn.sock, server_hostname=target.hostname):
                pass
        return {"status": "ok", "ms": round((time.monotonic() - start) * 1000, 2)}
    finally:
        conn.close()


def _endpoints():
    origin = os.getenv("SENLIN_ORIGIN")
    target = urlsplit(origin) if origin else None
    proxies = _proxy_map()
    raw = proxies.get("https") or proxies.get("all") or proxies.get("http")
    proxy = model = {"status": "unknown"}
    loopback = False
    if raw:
        clean = _port_only(raw)
        if not clean:
            return {"status": "unavailable"}, {"status": "skipped" if target else "unknown"}, False, False
        entry = urlsplit(clean)
        loopback = entry.hostname in ("127.0.0.1", "::1", "localhost")
        proxy = _probe(_connect, entry)
        if target:
            # Only standard, unauthenticated HTTPS-over-HTTP can be sampled here.
            # Never bypass a proxy, override exceptions, or repeat user credentials.
            if (target.scheme == "https" and entry.scheme == "http" and raw == proxies.get("https")
                    and not os.getenv("SENLIN_AUTH_PROXY") and "@" not in raw
                    and not urllib.request.proxy_bypass(target.hostname) and proxy["status"] == "ok"):
                model = _probe(_connect, target, entry, tls=True)
            else:
                model = {"status": "skipped"}
    elif target:
        model = _probe(_connect, target, tls=target.scheme == "https")
    return proxy, model, loopback, bool(raw and target and model["status"] != "skipped")


def _sample(previous):
    row = {"t": time.time()}
    try:
        route = _route()
    except Exception:
        route = None
    row["gateway"] = _probe(_ping, route[0]) if route and route[0] else {"status": "unavailable"}
    row["changed"] = bool(previous and route and previous != route)
    row["tunnel_hint"] = bool(route and route[2])
    try:
        row["proxy"], row["model"], row["loopback"], row["via_proxy"] = _endpoints()
    except Exception:
        row["proxy"] = row["model"] = {"status": "unavailable"}
    return row, route


def _worker(path, token):
    """Only this child blocks for probes. Bound even a stuck system DNS lookup."""
    folder = Path(path)
    previous = None
    while _active(folder, token):
        started = time.monotonic()
        result = []
        thread = threading.Thread(target=lambda: result.append(_sample(previous)), daemon=True)
        thread.start()
        while thread.is_alive() and _active(folder, token):
            if time.monotonic() - started >= _INTERVAL:
                return
            thread.join(1)
        if not result or not _active(folder, token):
            return
        sample, previous = result[0]
        with (folder / _FILE).open("a", encoding="ascii") as fp:
            fp.write(json.dumps(sample, allow_nan=False, separators=(",", ":")) + "\n")
        while time.monotonic() - started < _INTERVAL:
            if not _active(folder, token):
                return
            time.sleep(1)


def _number(value):
    return type(value) in (int, float) and 0 <= value <= 1e12 and math.isfinite(value)


def _stats(rows, key):
    probes = [r[key] for r in rows if isinstance(r.get(key), dict)]
    durations = [p["ms"] for p in probes if p.get("status") == "ok" and _number(p.get("ms"))]
    counts = Counter(p["status"] for p in probes if isinstance(p.get("status"), str))
    errors = {e: counts[e] for e in _ERRORS if counts[e]}
    failed = sum(errors.values())
    attempts = counts["ok"] + failed
    metrics = {"attempts": attempts, "ok": counts["ok"], "errors": errors}
    details = []
    if attempts:
        details.append(f"{counts['ok']}/{attempts} 次成功")
    if durations:
        metrics.update(median_ms=round(median(durations), 2), max_ms=max(durations))
        details.append(f"中位 {metrics['median_ms']:g} 毫秒，最高 {max(durations):g} 毫秒")
        if len(durations) > 1:
            deltas = [abs(a - b) for a, b in zip(durations, durations[1:])]
            metrics["variation_ms"] = round(sum(deltas) / len(deltas), 2)
            details.append(f"平均相邻波动 {metrics['variation_ms']:g} 毫秒")
    details.extend(f"{_ERRORS[err]} {n} 次" for err, n in errors.items())
    if counts["skipped"]:
        details.append(f"{counts['skipped']} 次无法确认代理通道，未尝试直连")
    if counts["unavailable"]:
        details.append(f"{counts['unavailable']} 次环境不支持采样")
    if failed:
        times = [r["t"] for r in rows if isinstance(r.get(key), dict) and r[key].get("status") in tuple(errors)]
        metrics.update(first_error=times[0], last_error=times[-1])
        try:
            first, last = (time.strftime("%H:%M:%S", time.localtime(t)) for t in (times[0], times[-1]))
            details.append(f"首次异常 {first}" + (f"，最近一次 {last}" if len(times) > 1 else ""))
        except (ValueError, OSError, OverflowError):
            pass
        level, status = "warn", "出现连接异常"
        if key == "gateway":
            if counts["ok"]:
                metrics["no_reply_pct"] = round(100 * failed / attempts, 1)
                details.append(f"回包缺失 {metrics['no_reply_pct']:g}%")
            level, status = ("warn", "回包不稳定") if counts["ok"] else ("na", "未收到回包")
    elif attempts:
        level, status = "ok", "采样时可达"
    else:
        level, status = "na", "未测到"
    return metrics, level, status, "，".join(details)


def _summarize(rows):
    checks, facts = [], {}
    first, last = rows[0]["t"], rows[-1]["t"]
    changes = sum(r.get("changed") is True for r in rows)
    summary = {"started": first, "ended": last, "samples": len(rows), "route_changes": changes,
               "checks": checks, "facts": facts}
    facts["网络采样"] = f"{len(rows)} 次，首尾相隔 {max(0, last - first):.0f} 秒，默认路由变化 {changes} 次"
    for key, name in (("gateway", "本地网络"), ("proxy", "代理入口"), ("model", "模型服务入口")):
        stats, level, status, info = _stats(rows, key)
        summary[key] = stats
        if key == "gateway":
            detail = f"默认网关 · {info or '未识别网关'}。"
            if stats["errors"]:
                detail += "网关可能限制回包，请对照同时段的代理和接口记录。"
            elif stats["ok"]:
                detail += "只覆盖到默认网关，无法据此判断外网带宽。"
            if changes:
                detail += f"默认路由变化 {changes} 次，检查网络切换。"
                level, status = "warn", "网络路径有变化"
        elif key == "proxy":
            name_prefix = "本机代理端口" if any(r.get("loopback") is True for r in rows) else "配置的代理端口"
            detail = f"{name_prefix} · {info}。只测建立连接，无法确认出口速度。" if info else "未识别单独的代理入口。"
        else:
            via = "经配置代理" if any(r.get("via_proxy") is True for r in rows) else "配置的服务地址"
            detail = (f"{via} · {info}。仅测连接，不含模型处理。"
                      if info else "本次没有可确认的模型服务地址。智能体内部的请求需另看记录。")
        checks.append(dict(name=name, level=level, status=status, detail=detail))
    hint = any(r.get("tunnel_hint") is True for r in rows)
    detail = "系统有隧道路由迹象。" if hint else "无法确认实际 VPN 节点。"
    checks.append(dict(name="VPN 线路", level="na", status="需线路对照" if hint else "证据不足",
                       detail=detail + "代理端口可用不能证明 VPN 稳定。保持本地网络不变，切换节点对照。"))
    return summary


def summarize(out: Path, *, start=None, end=None) -> dict:
    """Read existing samples only. No probe, child launch or arbitrary file content in the report."""
    folder = Path(out).resolve() / "timing" / "network"
    rows = []
    try:
        if not _safe(folder):
            return {}
        with (folder / _FILE).open("rb") as fp:
            for line in fp:
                try:
                    row = json.loads(line)
                except (ValueError, UnicodeError, RecursionError):
                    continue  # concurrent append or partial write on interruption
                if not isinstance(row, dict) or not _number(row.get("t")):
                    continue
                if (start is None or row["t"] >= start) and (end is None or row["t"] <= end):
                    rows.append(row)
    except OSError:
        return {}
    if not rows:
        return {}
    rows.sort(key=lambda row: row["t"])
    summary = _summarize(rows)
    # Report long intervals between observations, including the edges of the
    # task. Missing samples do not establish that a connection failed.
    stamps = [r["t"] for r in rows]
    if start is not None:
        stamps.insert(0, start)
    if end is not None:
        stamps.append(end)
    gaps = [b - a for a, b in zip(stamps, stamps[1:]) if b - a > 3 * _INTERVAL]
    if gaps:
        summary["gap_s"] = round(sum(gaps), 3)
        summary["gap_count"] = len(gaps)
        summary["facts"]["网络采样"] += (f"。超过 {3 * _INTERVAL} 秒无采样的间隔有 {len(gaps)} 段，"
                                      f"共 {sum(gaps):.0f} 秒。这些时间内的网络状态未知。")
    return summary
