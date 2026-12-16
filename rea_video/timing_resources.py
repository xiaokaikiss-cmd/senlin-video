"""Read-only local counters for the timing log. No extra packages or commands."""
from __future__ import annotations

import json
import os
import shutil
import stat
import sys
import time
from datetime import datetime
from pathlib import Path

from .task_dirs import task_id

if os.name == "nt":
    import ctypes

    class _MemoryStatus(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
                    ("total", ctypes.c_ulonglong), ("free", ctypes.c_ulonglong),
                    ("rest", ctypes.c_ulonglong * 5)]


def _memory():
    if os.name == "nt":
        status = _MemoryStatus()
        status.length = ctypes.sizeof(status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            return {"ram_mb": status.total >> 20, "available_mb": status.free >> 20}
    elif sys.platform.startswith("linux"):
        keys = {"MemTotal": "ram_mb", "MemAvailable": "available_mb"}
        return {keys[k]: int(v.split()[0]) // 1024 for k, v in
                (s.split(":", 1) for s in Path("/proc/meminfo").read_text().splitlines()) if k in keys}
    elif hasattr(os, "sysconf"):
        return {"ram_mb": os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE") >> 20}
    return {}


def _cpu_ticks():
    """Cumulative total and idle ticks, across all CPUs."""
    if os.name == "nt":
        idle, kernel, user = (ctypes.c_ulonglong() for _ in range(3))
        if ctypes.windll.kernel32.GetSystemTimes(
                ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            # Windows includes idle ticks in its kernel count.
            return kernel.value + user.value, idle.value
    elif sys.platform.startswith("linux"):
        with Path("/proc/stat").open() as f:
            # Guest ticks already appear in user/nice. Waiting on I/O isn't CPU work.
            ticks = [int(v) for v in f.readline().split()[1:9]]
        return sum(ticks), sum(ticks[3:5])


def _process_io():
    """Process transfer counters include non-disk I/O and exclude child processes."""
    if os.name == "nt":
        counters = (ctypes.c_ulonglong * 6)()
        # GetCurrentProcess() pseudo-handle, represented with the native pointer width.
        if ctypes.windll.kernel32.GetProcessIoCounters(ctypes.c_void_p(-1), counters):
            return counters[3], counters[4]
    elif sys.platform.startswith("linux"):
        counters = dict(line.split(":") for line in Path("/proc/self/io").read_text().splitlines())
        return int(counters["rchar"]), int(counters["wchar"])


def _recent_unfinished(folder, since):
    """Check the latest command only. Never load entire logs or follow links."""
    directory = folder / "timing"
    if not _ordinary(directory.lstat(), stat.S_ISDIR):
        return False
    path = max(directory.glob("*T*Z-*-*.jsonl"), default=None)
    if path is None or not _ordinary(path.lstat(), stat.S_ISREG):
        return False
    # File modification times can lag behind writes on Windows. Use the event
    # clock; if a record is incomplete, skip this observation and try next time.
    with path.open("rb") as f:
        first = json.loads(f.readline(4096))
        if first.get("event") != "start" or first.get("task_id") != task_id(folder):
            return False
        size = f.seek(0, os.SEEK_END)
        f.seek(max(0, size - 4096))
        tail = f.read(4096)
        if not tail.endswith(b"\n"):
            return False
        last = json.loads(tail.splitlines()[-1])
    if last.get("event") not in ("start", "machine", "pulse", "note", "begin", "end"):
        return False
    updated = datetime.fromisoformat(first["utc"]).timestamp() + last["t"]
    return since <= updated <= time.time()


def _ordinary(info, kind):
    # Junctions on Windows can be directories without being symbolic links.
    return kind(info.st_mode) and not (getattr(info, "st_file_attributes", 0)
                                       & stat.FILE_ATTRIBUTE_REPARSE_POINT)


class Sampler:
    """One instance per recorded command. Missing observations are never zeroes."""

    def __init__(self, folder, heartbeat=15):
        self.folder = Path(folder)
        self.heartbeat = heartbeat
        self.previous_cpu = None
        self.initial_io = None

    def _cpu(self):
        ticks = _cpu_ticks()
        if ticks is None:
            return {}
        prev, self.previous_cpu = self.previous_cpu, ticks
        if prev is not None:
            total, idle = ticks[0] - prev[0], ticks[1] - prev[1]
            if total > 0 and 0 <= idle <= total:
                return {"system_cpu_pct": round((total - idle) * 100 / total, 1)}
        return {}

    def _io(self):
        counts = _process_io()
        if counts is None:
            return {}
        if self.initial_io is None:
            self.initial_io = counts
        return {key: new - old for key, old, new in zip(
            ("io_read_bytes", "io_write_bytes"), self.initial_io, counts) if new >= old}

    def _siblings(self):
        """Recent, unfinished task folders, including ours. Not a window/API count."""
        if not task_id(self.folder):
            return {}
        since = time.time() - 2 * self.heartbeat
        count = 1
        with os.scandir(self.folder.parent) as entries:
            for entry in entries:
                folder = Path(entry.path)
                if folder == self.folder or not task_id(folder):
                    continue
                try:
                    # Each live report refresh replaces timing.html. Ignore old
                    # folders at directory-listing time, before opening any logs.
                    info = entry.stat(follow_symlinks=False)
                    if info.st_mtime >= since and _ordinary(info, stat.S_ISDIR):
                        count += int(_recent_unfinished(folder, since))
                except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError):
                    continue  # A disappearing or malformed sibling is not evidence.
        return {"active_tasks": count}

    def sample(self):
        result = {}
        for probe in (_memory, self._cpu, self._io,
                      lambda: {"disk_mb": shutil.disk_usage(self.folder).free >> 20}, self._siblings):
            try:
                result.update(probe())
            except Exception:
                pass  # An unavailable OS counter must not hide the others or affect the video.
        return result
