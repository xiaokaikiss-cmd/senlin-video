"""Allocate a fresh workspace once, then pass that directory through the analysis workflow."""
from __future__ import annotations

import errno
import re
import uuid
from datetime import datetime
from pathlib import Path

_TASK_NAME = re.compile(r"[0-9]{8}_[0-9]{6}_.+_([A-F0-9]{12})")


def task_id(folder: Path) -> str | None:
    """Only the random suffix is safe to include in a shareable timing report."""
    match = _TASK_NAME.fullmatch(folder.name)
    return match[1] if match else None


def new_task(video: str | Path, root: str | Path = "out") -> Path:
    """mkdir is the reservation. Never race an exists check or use another window's latest folder."""
    parent = Path(root).expanduser().resolve()
    parent.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", Path(video).stem).strip(" .") or "video"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    while True:
        suffix = uuid.uuid4().hex[:12].upper()
        folder = parent / f"{timestamp}_{stem}_{suffix}"
        try:
            folder.mkdir()
            return folder
        except FileExistsError:
            continue
        except OSError as exc:
            # Adding the timestamp and suffix to a valid filename may exceed a filesystem limit.
            if stem == "video" or (exc.errno != errno.ENAMETOOLONG and getattr(exc, "winerror", None) != 206):
                raise
            stem = "video"


def output_info(folder: Path) -> dict:
    return {"out": str(folder), "task_id": task_id(folder), "timing": str(folder / "timing.html")}
