"""Reuse the initial cut detector between survey rounds and the final breakdown."""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from . import shots, survey
from .diagnostics import measured, span
from .media import VideoInfo
from .reuse import file_key, read_cache, write_cache
from .util import _json_default


# Bump if the frame measurements, cut detector or block-change formula changes.
_VERSION = 1
_CURVES = ("hist_dist", "pix_diff", "changed", "luma", "block_change")


def _key(video: str, info: VideoInfo) -> list | None:
    revision = file_key(video)
    if not revision or not isinstance(info, VideoInfo):
        return None
    return [_VERSION, revision, info.width, info.height, info.rotation, info.fps, info.duration,
            info.nb_frames, info.vcodec, shots.THUMB_W, list(survey.SPEED_GRID), cv2.__version__, np.__version__]


def _save(path: Path, key: list, track: shots.FrameTrack, detected: list[shots.Shot]) -> None:
    # The full detector needs thumbnails and histograms, but all subsequent
    # survey decisions use only the curves. Never store the video frames.
    if not track.n or len(track.thumbs) != track.n:
        return
    track.block_change = survey.block_changes(track, 0, track.n)
    curves = {k: getattr(track, k).tolist() for k in _CURVES}
    if track.times is not None:
        curves["times"] = track.times.tolist()
    # Preserve the detector's unrounded scores, beats and transition bounds.
    # All shots share the same PTS array, serialized just once above.
    rows = [{k: v for k, v in vars(s).items() if k != "times"} for s in detected]
    write_cache(path, {"key": key, "fps": track.fps, "duration": track.duration, "curves": curves,
                       "last_frame_end": track.last_frame_end, "shots": json.loads(json.dumps(rows, default=_json_default))})


def _load(path: Path, key: list) -> tuple[shots.FrameTrack, list[shots.Shot]] | None:
    data = read_cache(path)
    if data.get("key") != key:
        return None
    try:
        curves = {k: np.asarray(v, dtype=float) for k, v in data["curves"].items()}
        n = len(curves["luma"])
        if (not n or not set(_CURVES).issubset(curves)
                or any(v.shape != (n,) or not np.isfinite(v).all() for v in curves.values())):
            return None
        track = shots.FrameTrack(fps=data["fps"], duration=data["duration"],
                                 last_frame_end=data["last_frame_end"], **curves)
        detected = [shots.Shot(times=track.times, **row) for row in data["shots"]]
        start = 0
        for i, s in enumerate(detected, 1):
            if s.index != i or s.fps != track.fps or s.start_frame != start or s.end_frame <= start:
                return None
            start = s.end_frame
        if start == n:
            return track, detected
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return None
    return None


def scan(video: str, info: VideoInfo, out: Path, build_track, detect_shots, *, need_thumbs: bool = False):
    """Only reuse raw observations and machine cuts, never a reviewer's answers."""
    path = out / ".reuse" / "scan.json"
    key = None if need_thumbs else _key(video, info)
    if key and path.is_file():
        with span("读取帧轨迹与初步切镜") as stats:
            cached = _load(path, key)
            if cached is not None and key == _key(video, info):
                stats["shots"] = len(cached[1])
                return cached
    track = measured("构建帧轨迹", build_track, video, info)
    with span("检测镜头") as stats:
        detected = detect_shots(track)
        stats["shots"] = len(detected)
    if key and key == _key(video, info):
        _save(path, key, track, detected)
    return track, detected
