"""Use this task's actual audio input. Never choose an API or a model by name.

The host can opt in to a handoff when its current session accepts audio. Only a
confirmed response for this particular recording suppresses local transcription.
No transcript, media path or model name is written to the diagnostics stream.
"""
from __future__ import annotations

import json
import subprocess
import uuid
from pathlib import Path

from . import speech
from .diagnostics import measured, note, span
from .i18n import T, set_lang
from .task_dirs import output_info
from .util import LOG, read_json


def _lines(rows, duration: float) -> list[dict]:
    """Reject incomplete answers instead of dropping phrases from the script."""
    if not isinstance(rows, list):
        return []
    result = []
    for row in rows:
        if not isinstance(row, dict):
            return []
        a, z, text = row.get("start"), row.get("end"), row.get("text")
        if not isinstance(text, str) or not text.strip():
            return []
        if not all(type(n) in (int, float) for n in (a, z)) or not (0 <= a < z <= duration):
            return []
        result.append({"start": a, "end": z, "text": text.strip(),
                       **{k: row[k].strip() for k in ("speaker", "delivery") if isinstance(row.get(k), str)}})
    return sorted(result, key=lambda line: line["start"])


def _source(b: dict, out: Path) -> tuple[Path, bool]:
    # An old stems/ from a different invocation is not enough to identify this audio.
    stems = b.get("stems") or {}
    for part in ("vocals", "original"):
        file = out / "stems" / f"{part}.wav"
        if stems.get(part) == file.name and file.is_file() and (part != "vocals" or stems.get("ok")):
            return file, part == "vocals"
    return Path(b["source"]["path"]), False


def _prosody(heard: dict, src: Path, on_stem: bool):
    if not heard.get("lines"):
        return
    from . import prosody
    from .media import extract_audio

    try:
        # A backing track distorts pitch and level. Only measure them on isolated vocals.
        with span("分析语调与音量"):
            x = extract_audio(src, 16000) if on_stem else None
            for line, metrics in zip(heard["lines"], prosody.measure(x, 16000, heard["lines"], pitch=on_stem)):
                if metrics:
                    line["prosody"] = metrics
    except Exception as exc:
        LOG.warning("Could not measure speech prosody (%s)", type(exc).__name__)


def _local(b: dict, out: Path, *, fallback: bool = False):
    route = b["audio_route"]
    if not route["allow_local"]:
        route.update(status="disabled", provider="none")
        return
    src, on_stem = _source(b, out)
    who = b.get("speakers") or {}
    turns = who.get("turns") if who.get("count", 0) >= 2 else None
    lang = route["language"]
    route.update(provider="zipformer-bn" if lang == "bn" else "sensevoice", fallback=fallback)
    try:
        if not speech.available():
            heard = {"ok": False, "reason": "not_installed"}
        elif not src.is_file():
            heard = {"ok": False, "reason": "media_unavailable"}
        else:
            with span("语音转写"):
                heard = dict(speech.transcribe(src, language=lang, turns=turns),
                             source="vocals_stem" if on_stem else "mix")
    except Exception as exc:
        LOG.warning("Local transcription unavailable (%s)", type(exc).__name__)
        heard = {"ok": False, "reason": "recognition_failed"}
    b["speech"] = heard
    if not heard.get("ok"):
        missing = heard.get("reason") == "not_installed"
        note("语音转写未完成", group="fallback", unavailable=missing)
        route.update(status="unavailable", reason=heard.get("reason") if missing or heard.get("reason") == "media_unavailable"
                     else "recognition_failed")
        route["next"] = (T("在运行本工具的 Python 环境里执行 python -m pip install \"sherpa-onnx>=1.12\"。",
                           "Run python -m pip install \"sherpa-onnx>=1.12\" in this tool's Python environment. ")
                         if missing else T("检查原片、音轨和本地识别模型。", "Check the recording and the local speech model. "))
        route["next"] += T("然后仅执行 rea-video audio 加本次任务目录即可补做语音识别。",
                           "Then run rea-video audio with this task directory to retry transcription only.")
        return
    route.update(status="done")
    route.pop("reason", None)
    route.pop("next", None)
    audio = b["audio"]
    if speech.settle(heard, audio.setdefault("voice", {}), b["source"]["duration"], on_stem=on_stem) and on_stem:
        from .audio import refine_with_stems

        try:
            measured("按转写校正人声特征", refine_with_stems, audio, src, repetition=False)
        except Exception as exc:
            LOG.warning("Could not refine voice features (%s)", type(exc).__name__)
    route["lines"] = len(heard.get("lines") or [])
    note("本地语音转写完成", group="result", lines=route["lines"], fallback=fallback, sensevoice=lang != "bn")
    _prosody(heard, src, on_stem)


def _handoff(b: dict, out: Path):
    src, _ = _source(b, out)
    token = uuid.uuid4().hex
    media = src
    # With separation disabled the input may be a video. Give an audio-capable
    # host a real WAV even when it cannot accept video or open the source path.
    if src == Path(b["source"]["path"]):
        media = out / f"audio_{token}.wav"
        with span("导出待听音轨"):
            subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(src), "-vn", "-ac", "1",
                            "-ar", "16000", "-c:a", "pcm_s16le", str(media)], check=True, capture_output=True)
    answers = out / "audio_answers.json"
    if answers.exists():
        answers = out / f"audio_answers_{token}.json"
    template = {"id": token, "heard": False, "no_speech": False, "lines": []}
    with answers.open("x", encoding="utf-8") as fp:
        json.dump(template, fp, indent=2)
    b["audio_route"].update(status="waiting", provider="agent", id=token, media=media.relative_to(out).as_posix(),
                            answers=answers.name)
    note("等待智能体听音", group="handoff")


def prepare_audio(b: dict, out: Path, *, asr: bool, agent_audio: bool) -> None:
    """Set a transcript or return a task-local handoff. --no-asr always prohibits local fallback."""
    b["speech"] = {}
    if not b["source"].get("has_audio"):
        b["audio_route"] = {"status": "no_audio", "provider": "none"}
        return
    vlm = b["analysis"]["vlm"]
    narration = (b.get("whole_video_vlm") or {}).get("narration") or {}
    if vlm.get("whole_audio") and vlm.get("whole_media") == "clip":
        rows = _lines(narration.get("lines"), b["source"]["duration"])
        if rows:
            # A user-enabled reader already heard the full clip. Reuse the answer
            # for timed subtitles, speaker matching and the remake prompts.
            b["speech"] = {"ok": True, "source": "whole_audio", "lines": rows,
                           "language": narration.get("language") or ""}
            b["audio_route"] = {"status": "done", "provider": "whole_audio", "lines": len(rows)}
            note("沿用整片听音结果", group="result", lines=len(rows))
            _prosody(b["speech"], *_source(b, out))
            return
    b["audio_route"] = {"allow_local": asr, "language": speech.asr_lang() if asr else "auto"}
    if agent_audio:
        try:
            _handoff(b, out)
            return
        except (OSError, subprocess.SubprocessError):
            note("导出听音任务失败", group="fallback")
    _local(b, out, fallback=agent_audio)


def _answer(route: dict, out: Path, duration: float) -> list[dict] | None:
    token = route.get("id")
    if (not isinstance(token, str) or len(token) != 32 or any(c not in "0123456789abcdef" for c in token)
            or route.get("answers") not in ("audio_answers.json", f"audio_answers_{token}.json")):
        return None
    try:
        data = json.loads((out / route["answers"]).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("id") != token or data.get("heard") is not True:
        return None
    if data.get("no_speech") is True:
        return [] if data.get("lines") == [] else None
    return _lines(data.get("lines"), duration) or None


def resolve_pending(b: dict, out: Path) -> bool:
    """Resolve at most once, before formatting the next review or plan."""
    route = b.get("audio_route") or {}
    if route.get("status") != "waiting":
        return False
    with span("核对智能体听音结果"):
        lines = _answer(route, out, b["source"]["duration"])
    if lines is None:
        note("智能体没有返回有效听音结果", group="fallback")
        _local(b, out, fallback=True)
    else:
        b["speech"] = {"ok": True, "source": "agent", "lines": lines}
        route.update(status="done", lines=len(lines))
        note("采用智能体听音结果", group="result", lines=len(lines))
        if lines:
            voice = b["audio"].setdefault("voice", {})
            if not voice.get("present"):
                voice.update(present=True, detected_by="agent_audio", segments=[[r["start"], r["end"]] for r in lines])
            if b.get("speakers", {}).get("ok"):
                from .speakers import name_speakers

                name_speakers(b["speakers"], lines)
            _prosody(b["speech"], *_source(b, out))
    return True


def cmd_audio(args) -> int:
    """Finish a handoff or retry a failed local pass without decoding shots again."""
    out = Path(args.out).expanduser().resolve()
    b = read_json(out / "breakdown.json")
    set_lang(b.get("lang", "zh"))
    route = b.get("audio_route") or {}
    if route.get("status") == "unavailable":
        _local(b, out, fallback=route.get("fallback", False))
    elif not resolve_pending(b, out):
        print(json.dumps({**output_info(out), "audio": route, "changed": False}, ensure_ascii=False))
        return 0
    from .pipeline import finalize

    finalize(b, out)
    print(json.dumps({**output_info(out), "audio": route, "changed": True}, ensure_ascii=False))
    return 0
