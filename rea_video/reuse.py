"""Small task-local caches for reproducible intermediate results. A miss is always safe."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile


if os.name == "nt":
    import ctypes
    import msvcrt
    from ctypes import wintypes

    _basic_info = ctypes.WinDLL("kernel32").GetFileInformationByHandleEx
    _basic_info.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD)
    _basic_info.restype = wintypes.BOOL

    def _change_time(f) -> int:
        # Python's Windows st_ctime is creation time. NTFS ChangeTime also
        # changes when a replacement is copied with its old LastWriteTime.
        info = (ctypes.c_int64 * 5)()  # FILE_BASIC_INFO, fourth field is ChangeTime
        handle = msvcrt.get_osfhandle(f.fileno())
        if not _basic_info(handle, 0, ctypes.byref(info), ctypes.sizeof(info)) or not info[3]:
            raise OSError("Change time unavailable")
        return info[3]


def file_key(path: str | Path | None) -> str | None:
    """Opaque key for a local file revision. Do not store users' source paths in cache files."""
    if not path:
        return None
    try:
        p = Path(path).absolute()
        s = p.stat()
        if not stat.S_ISREG(s.st_mode) or not s.st_ino:
            return None
        with p.open("rb") as f:
            changed = _change_time(f) if os.name == "nt" else s.st_ctime_ns
            meta = (os.path.normcase(str(p)), s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, changed)
            h = hashlib.sha256(repr(meta).encode("utf-8"))
            # A rapid overwrite can occur within one filesystem timestamp tick.
            for offset in sorted({0, max(0, s.st_size // 2 - 1024), max(0, s.st_size - 2048)}):
                f.seek(offset)
                h.update(f.read(2048))
        return h.hexdigest()
    except (OSError, ValueError):
        return None


def _encode(data: dict) -> bytes:
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def read_cache(path: Path) -> dict:
    try:
        record = json.loads(path.read_bytes())
        data = record.get("data") if isinstance(record, dict) else None
        if isinstance(data, dict) and record.get("sha256") == hashlib.sha256(_encode(data)).hexdigest():
            return data
    except (OSError, ValueError, RecursionError, OverflowError):
        pass
    return {}


def write_cache(path: Path, data: dict) -> None:
    """Publish the complete entry at once. Read-only outputs can still be processed."""
    temp = None
    try:
        body = _encode(data)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
            temp = Path(f.name)
            f.write(b'{"sha256":"' + hashlib.sha256(body).hexdigest().encode("ascii") + b'","data":')
            f.write(body)
            f.write(b"}")
        temp.replace(path)
    except (OSError, TypeError, ValueError, RecursionError):
        if temp:
            try:
                temp.unlink(missing_ok=True)
            except OSError:
                pass


def _video_hashes(path: Path) -> tuple[str, str]:
    """One pass for the original 64 MiB source identifier and the full VIDEO.md digest."""
    digest = hashlib.sha256()
    head = None
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
            if head is None and f.tell() == 64 << 20:
                head = digest.hexdigest()
    full = digest.hexdigest()
    return head or full, full


def video_hashes(path: Path, out: Path | None) -> tuple[str, str]:
    token = file_key(path) if out else None
    if token:
        entry = read_cache(out / ".reuse" / "source.json")
        if entry.get("source") == token:
            head, full = entry.get("head"), entry.get("full")
            if all(isinstance(v, str) and len(v) == 64 for v in (head, full)):
                return head, full
    head, full = _video_hashes(path)
    if token and token == file_key(path):
        write_cache(out / ".reuse" / "source.json", {"source": token, "head": head, "full": full})
    return head, full
