"""Local, best-effort timing for senlin-video. Only fixed labels and selected metrics go to disk."""
from __future__ import annotations

import contextvars
import errno
import http.client
import json
import logging
import math
import os
import platform
import re
import shutil
import socket
import ssl
import subprocess
import sys
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path
from urllib.error import HTTPError, URLError

from . import __version__
from .task_dirs import task_id

LOG = logging.getLogger("rea_video")
_current = contextvars.ContextVar("video_timer", default=None)
_parent = contextvars.ContextVar("video_step", default=None)
_HEARTBEAT = 15  # reporting cadence only, never a task timeout


def _metrics(values):
    """Never serialize arbitrary strings, exception bodies, paths, model names or URLs."""
    clean = {}
    for key, value in values.items():
        if isinstance(value, (bool, int)) or (isinstance(value, float) and math.isfinite(value)):
            clean[key] = value
        elif key == "vlm_status" and value in ("ok", "failed", "partial", "not_configured", "off"):
            clean[key] = value
        elif key == "fingerprint" and isinstance(value, str) and re.fullmatch("[0-9a-f]{12}", value):
            clean[key] = value
        elif key == "mode" and value in ("mute_clip", "frames_only"):
            clean[key] = value
    return clean


def _error(exc):
    try:
        return _classify(exc)
    except Exception:
        return {"error": "other"}


def _classify(exc):
    """Classify before a client catches the failure, never keep its message or traceback."""
    if isinstance(exc, HTTPError) and isinstance(exc.code, int):
        return {"error": "http", "http_status": exc.code}
    if isinstance(exc, URLError):
        exc = exc.reason
    if isinstance(exc, http.client.HTTPException):
        code = "connection"
    elif isinstance(exc, (TimeoutError, subprocess.TimeoutExpired)):
        code = "timeout"
    elif isinstance(exc, socket.gaierror):
        code = "dns"
    elif isinstance(exc, ssl.SSLError):
        code = "tls"
    elif isinstance(exc, ConnectionRefusedError):
        code = "refused"
    elif isinstance(exc, ConnectionError):
        code = "connection"
    elif isinstance(exc, KeyboardInterrupt):
        code = "interrupt"
    elif isinstance(exc, FileNotFoundError):
        code = "missing"
    elif isinstance(exc, PermissionError):
        code = "permission"
    elif isinstance(exc, MemoryError):
        code = "memory"
    elif isinstance(exc, OSError) and exc.errno == errno.ENOSPC:
        code = "disk"
    elif isinstance(exc, OSError) and exc.errno in (errno.ENETUNREACH, errno.EHOSTUNREACH):
        code = "unreachable"
    elif type(exc).__name__ == "MediaError":
        code = "tools" if "not found on PATH" in str(exc) else "media"
    elif isinstance(exc, SystemExit):
        code = "configuration"
    elif isinstance(exc, (ValueError, TypeError, KeyError)):
        code = "format"
    elif isinstance(exc, subprocess.CalledProcessError):
        code = "process"
    else:
        code = "other"
    return {"error": code}


def _machine(folder):
    from .util import _usable_cpus, model_threads

    result = {"system": platform.system(), "arch": platform.machine(), "cpus": _usable_cpus(),
              "python": platform.python_version(), "version": __version__, "threads": model_threads(),
              "ffmpeg": bool(shutil.which("ffmpeg")), "ffprobe": bool(shutil.which("ffprobe"))}
    # Read a processor model only, never the machine/host name or a hardware serial number.
    try:
        if os.name == "nt":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
                result["processor"] = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        elif sys.platform.startswith("linux"):
            with Path("/proc/cpuinfo").open() as fp:
                result["processor"] = next(s.split(":", 1)[1].strip() for s in fp if s.startswith("model name"))
    except (ImportError, OSError, StopIteration, IndexError):
        pass
    return result


def network_config():
    """Observe configuration, never connect or record any proxy/endpoint value."""
    if _current.get() is not None:
        try:
            from .util import _proxy_map
            proxies = _proxy_map()
            note("代理设置", group="config", proxy=any(proxies.get(k) for k in ("http", "https", "all")),
                 bypass_rules=bool(proxies.get("no")))
        except Exception:
            pass


def monitor(out, **kwargs):
    try:
        from .network_watch import touch
        touch(out, **kwargs)
    except Exception:
        LOG.debug("网络采样暂不可用")


class _Run:
    def __init__(self, out, command):
        self.out = Path(out).expanduser().resolve()
        self.start = time.perf_counter()
        self.cpu = time.process_time()
        now = datetime.now(timezone.utc)
        self.key = now.strftime("%Y%m%dT%H%M%S%fZ") + "-" + uuid.uuid4().hex[:10]
        self.path = self.out / "timing" / f"{self.key}-{command}.jsonl"
        self.lock = threading.Lock()
        self.report_lock = threading.Lock()
        self.stopped = threading.Event()
        self.watching = self.complete = False
        self.writer = None
        self.sequence = 0
        self.sampler = None
        self.status = "ok"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.writer = self.path.open("x", encoding="utf-8", buffering=1)
        self.emit("start", schema=1, command=command, task_id=task_id(self.out), utc=now.isoformat(), t=0)

    def emit(self, event, **payload):
        with self.lock:
            if self.writer is None:
                return
            self.sequence += 1
            payload.setdefault("t", round(time.perf_counter() - self.start, 6))
            try:
                row = {"event": event, "seq": self.sequence, **payload}
                self.writer.write(json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(",", ":")) + "\n")
                return self.sequence
            except Exception:
                self._close()
                LOG.warning("无法继续写入耗时日志，视频任务照常执行")

    def _close(self):
        writer, self.writer = self.writer, None
        if writer:
            try:
                writer.close()
            except Exception:
                pass

    def sample(self):
        values = {"cpu_s": round(time.process_time() - self.cpu, 4)}
        try:
            if self.sampler is None:
                from .timing_resources import Sampler
                self.sampler = Sampler(self.out, heartbeat=_HEARTBEAT)
            values.update(_metrics(self.sampler.sample()))
        except Exception:
            pass  # restricted systems may forbid reading individual counters
        return values

    def watch(self):
        while not self.stopped.wait(_HEARTBEAT):
            with self.report_lock:
                if self.stopped.is_set() or not self.writer:
                    return
                if self.watching:
                    monitor(self.out)
                self.emit("pulse", **self.sample())
                self.snapshot()

    def snapshot(self):
        try:
            from .timing_report import write_report

            write_report(self.out, self.path, live=True)
            return True
        except Exception:
            pass  # the append-only log is authoritative, including during an interrupted write

    def finish(self, exc):
        self.stopped.set()
        failure = _error(exc) if exc is not None else {}
        if exc is not None:
            self.status = "interrupted" if isinstance(exc, KeyboardInterrupt) else "error"
        if self.watching and (self.complete or self.status != "ok"):
            monitor(self.out, finish=True)
        with self.report_lock:
            self.emit("finish", status=self.status, **failure, **self.sample())
            with self.lock:
                self._close()
        from .timing_report import write_report

        write_report(self.out, self.path)


@contextmanager
def record(out, command):
    """Do not let an unavailable diagnostic path or broken renderer mask a task result."""
    run = None
    try:
        run = _Run(out, command)
        try:
            run.emit("machine", **_machine(run.out), **run.sample())
        except Exception:
            run.emit("pulse", **run.sample())
        if run.snapshot():
            LOG.info("耗时报告 · %s · %s", task_id(run.out) or command, run.out / "timing.html")
        threading.Thread(target=run.watch, name="senlin-timing", daemon=True).start()
    except Exception:
        LOG.warning("耗时日志未能完整启动，视频任务照常执行")
    token = _current.set(run)
    parent = _parent.set(None)
    failure = None
    try:
        yield run
    except BaseException as exc:
        failure = exc
        raise
    finally:
        _parent.reset(parent)
        _current.reset(token)
        if run is not None:
            try:
                run.finish(failure)
            except Exception:
                LOG.warning("未能生成耗时报告，可用 rea-video timing 读取已有记录")


def _event(run, event, **payload):
    # Even an unexpected logging failure must leave the original return value / exception intact.
    try:
        return run.emit(event, **payload)
    except Exception:
        return None


def note(name, *, group, **metrics):
    run = _current.get()
    if run:
        _event(run, "note", name=name, group=group, parent=_parent.get(), **_metrics(metrics))


@contextmanager
def span(name, *, group="local", **metrics):
    """Time one operation, including failures, and link nested/parallel work to its parent."""
    run = _current.get()
    if run is None:
        yield metrics
        return
    started = time.perf_counter()
    step = _event(run, "begin", name=name, group=group, parent=_parent.get(), **_metrics(metrics))
    token = _parent.set(step)
    failure = {}
    try:
        yield metrics
    except BaseException as exc:
        failure = _error(exc)
        raise
    finally:
        _parent.reset(token)
        if metrics.get("returncode"):
            failure.setdefault("error", "process")
        details = {**_metrics(metrics), **failure}
        _event(run, "end", step=step, name=name, group=group, duration_s=round(time.perf_counter() - started, 6),
                 **details)


def timed(name, *, group="local"):
    return span(name, group=group)


def measured(name, func, /, *args, **kwargs):
    with span(name):
        return func(*args, **kwargs)


def submit(pool, name, func, /, *args, **kwargs):
    return pool.submit(contextvars.copy_context().run, measured, name, func, *args, **kwargs)


def trace_decompose(func):
    @wraps(func)
    def invoke(video, out_dir, **kwargs):
        if _current.get() is not None:
            return func(video, out_dir, **kwargs)
        with record(out_dir, "decompose"):
            network_config()
            return func(video, out_dir, **kwargs)
    return invoke
