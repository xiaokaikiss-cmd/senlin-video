"""Optional local agent timings. No transcript, prompt, tool output or model name is persisted.

The analysis program and the agent run in different processes. A trace start command
issues a one-use receipt. Only the hook receiving that command's result can claim it.
There is no global "latest video" and successful pairing requires a dedicated task.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import uuid
from pathlib import Path

from .task_dirs import task_id

_PHASES = {"review": "看图复核", "survey": "预览分镜", "audio": "智能体听音", "research": "查阅资料",
           "prompts": "编写提示词", "verify": "核对复刻方案"}
_TOOLS = {"shell": "执行命令", "read": "读取文件", "write": "编辑文件", "image": "查看画面",
          "search": "搜索资料", "web": "读取网页", "tool": "其他工具"}
_RECEIPT = re.compile(r"senlin-phase:([0-9A-F]{12}):([0-9a-f]{32})\b")


def _load(path):
    try:
        if path.is_file() and not path.is_symlink():
            row = json.loads(path.read_bytes())
            if isinstance(row, dict):
                return row
    except (ValueError, OSError, RecursionError):
        pass
    return {}


def _create(path, row):
    with path.open("x", encoding="ascii") as f:
        json.dump(row, f, allow_nan=False)


def _folder(out):
    folder = out / "timing" / "agent"
    if folder.resolve() != folder:
        raise ValueError("redirected event directory")
    return folder


def _record(folder, **fields):
    if _safe_event(fields):
        _create(folder / f"span-{uuid.uuid4().hex}.json", fields)


def _safe_event(row):
    """Rebuild fields from a closed vocabulary even if a local file has been edited."""
    a, b = row.get("start"), row.get("stop")
    if not all(type(t) in (int, float) and t > 0 and math.isfinite(t) for t in (a, b)) or a > b:
        return
    source, kind, status = row.get("source"), row.get("kind"), row.get("status")
    if status not in ("ok", "error", "cancelled"):
        return
    if source == "manual" and kind == "phase":
        name = _PHASES.get(row.get("code"))
    elif source in ("codex", "opencode") and kind == "tool":
        name = _TOOLS.get(row.get("code"))
    elif source in ("codex", "opencode") and kind == "model":
        name = "模型请求" if source == "codex" else "模型请求至收到响应头"
        if source == "opencode" and status == "error" and "http_status" not in row:
            name = "模型请求至出现错误"
    elif source == "opencode" and kind == "retry":
        name = "重试决定至再次请求"
    else:
        return
    if name:
        result = dict(start=float(a), stop=float(b), source=source, kind=kind, status=status, name=name)
        http = row.get("http_status")
        if kind == "model" and type(http) is int and 100 <= http <= 599:
            result["http_status"] = http
        return result


def read_events(out: Path) -> list[dict]:
    """Return only completed intervals. Only phase labels describe the purpose of the work."""
    rows = []
    try:
        for path in _folder(Path(out).resolve()).glob("span-*.json"):
            try:
                event = _safe_event(_load(path))
                if event:
                    rows.append(event)
            except (TypeError, OverflowError):
                pass
    except (ValueError, OSError, RuntimeError):
        pass
    return sorted(rows, key=lambda e: (e["start"], e["stop"]))


def _release(out, folder, state):
    nonce = state.get("nonce")
    if not isinstance(nonce, str) or not re.fullmatch("[0-9a-f]{32}", nonce):
        return
    owner = folder / f"owner-{nonce}.json"
    key = _load(owner).get("codex")
    if isinstance(key, str) and re.fullmatch("[0-9a-f]{64}", key):
        index = out.parent / f".senlin-{key}.json"
        if _load(index).get("nonce") == nonce:
            index.unlink(missing_ok=True)
    owner.unlink(missing_ok=True)
    for pending in folder.glob(f"pending-{nonce}-*.json"):
        pending.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Called by rea-video trace OUT start|stop PHASE."""
    p = argparse.ArgumentParser(prog="rea-video trace", description="记录智能体处理阶段，仅保存起止时间和环节名称。")
    p.add_argument("out", type=Path, help="当前任务目录")
    p.add_argument("action", choices=("start", "stop"))
    p.add_argument("phase", choices=_PHASES)
    p.add_argument("--failed", action="store_true", help="标明本阶段未成功完成")
    args = p.parse_args(argv)
    try:
        from .network_watch import phase_lease

        out = args.out.expanduser().resolve(strict=True)
        folder = _folder(out)
        folder.mkdir(parents=True, exist_ok=True)
        active = folder / "active.json"
        previous = _load(active)
        if args.action == "stop":
            if previous.get("code") != args.phase:
                print("没有找到此阶段的开始记录，继续复刻。", file=sys.stderr)
                return 0
            _record(folder, source="manual", kind="phase", code=args.phase,
                    start=previous.get("start"), stop=time.time(), status="error" if args.failed else "ok")
            if not args.failed and previous.get("watch"):
                # Hand back to the short CLI idle period before removing the phase.
                phase_lease(out, expected=previous["watch"])
            active.unlink()
            _release(out, folder, previous)
            if args.failed:
                # There may never be a next video command to refresh this file.
                from .diagnostics import monitor
                from .timing_report import write_report
                monitor(out, finish=True)
                logs = sorted((out / "timing").glob("*T*Z-*-*.jsonl"))
                if logs:
                    try:
                        write_report(out, logs[-1])
                    except Exception:
                        pass
        else:
            watch = phase_lease(out)
            if previous:  # after an interrupted run, never count the pause as measured work
                active.unlink()
                _release(out, folder, previous)
            nonce = uuid.uuid4().hex
            _create(active, dict(code=args.phase, nonce=nonce, start=time.time(), **watch))
            if task_id(out):
                print(f"senlin-phase:{task_id(out)}:{nonce}")
    except (ValueError, OSError, RuntimeError, OverflowError):
        print("阶段时间未能写入，请检查任务目录。复刻可继续。", file=sys.stderr)
    return 0


def _digest(*fields):
    return hashlib.sha256(json.dumps(fields).encode("ascii")).hexdigest()


def _receipt(event):
    # Only inspect the output of an explicit phase-start shell invocation.
    if event.get("hook_event_name") != "PostToolUse" or event.get("tool_name") != "Bash":
        return
    command = (event.get("tool_input") or {}).get("command")
    if not isinstance(command, str) or not re.search(r"\brea[-_]video(?:\.exe)?['\"]?\s+trace\b.*?\sstart\s", command, re.S):
        return
    matches = _RECEIPT.findall(json.dumps(event.get("tool_response")))
    if len(set(matches)) == 1:
        return matches[0]


def _binding(root, event):
    session, turn = event.get("session_id"), event.get("turn_id")
    if not all(isinstance(v, str) and v for v in (session, turn)):
        return
    key = _digest(session, turn)
    index = root / f".senlin-{key}.json"
    receipt = _receipt(event)
    if receipt:
        task, nonce = receipt
    else:
        row = _load(index)
        task, nonce = row.get("task"), row.get("nonce")
        if not _RECEIPT.fullmatch(f"senlin-phase:{task}:{nonce}"):
            return
    matches = [p for p in root.glob(f"*_{task}") if task_id(p) == task and p.resolve() == p]
    if len(matches) != 1:
        return
    folder = _folder(matches[0])
    active = folder / "active.json"
    state = _load(active)
    if state.get("nonce") != nonce:
        return
    owner = folder / f"owner-{nonce}.json"
    if receipt:
        _create(owner, {"codex": key})  # exclusive, cannot claim someone else's receipt
        # A new phase in the same turn supersedes an unfinished one.
        if _load(index).get("task"):
            index.unlink()
        _create(index, dict(task=task, nonce=nonce))
    elif _load(owner).get("codex") == key:
        _pulse(active, state)
        return folder, nonce


def _pulse(active, state):
    """A paired event renews its own phase, never the sampler file itself."""
    if not state.get("watch") or "PYTEST_CURRENT_TEST" in os.environ or os.getenv(
            "SENLIN_NETWORK_WATCH", "").strip().lower() in ("off", "false", "no", "0"):
        return
    try:
        info = active.stat()
        if (info.st_nlink == 1 and not active.is_symlink() and
                abs(time.time() - info.st_mtime) < state.get("watch_idle", 0)):
            os.utime(active)
    except (OSError, TypeError, ValueError):
        pass  # Optional monitoring never interferes with event recording.


def _tool_code(name):
    name = str(name).lower().split("__")[-1]
    return {"bash": "shell", "apply_patch": "write", "edit": "write", "write": "write",
            "read": "read", "view_image": "image", "web_search": "search",
            "web_search_call": "search", "web_fetch": "web"}.get(name, "tool")


def _codex(root: Path, event: dict):
    """Synchronous observer. Events outside a paired phase/turn have no side effects."""
    stamp = time.time()
    hook = event.get("hook_event_name")
    if hook not in ("PreModelRequest", "PostModelRequest", "PreToolUse", "PostToolUse"):
        return
    target = _binding(root, event)
    if not target:
        return
    folder, nonce = target
    if hook.endswith("ToolUse"):
        call = event.get("tool_use_id")
        if not isinstance(call, str) or not call:
            return
        kind, code, status = "tool", _tool_code(event.get("tool_name")), "ok"
        response = event.get("tool_response")
        if isinstance(response, dict):
            exit_code = response.get("exit_code")
            if response.get("isError") is True or (type(exit_code) is int and exit_code != 0):
                status = "error"
    else:
        kind, code, call = "model", "model", event.get("agent_id")
        status = {"completed": "ok", "failed": "error", "cancelled": "cancelled"}.get(event.get("status"))
    pending = folder / f"pending-{nonce}-{_digest(kind, call)}.json"
    if hook.startswith("Pre"):
        if pending.exists():
            # The model API doesn't always supply a request ID. Drop ambiguous overlaps.
            depth = int(_load(pending).get("depth", 1))
            pending.unlink()
            _create(pending, {"depth": depth + 1})
            return
        _create(pending, {"start": stamp})
    elif pending.exists():
        state = _load(pending)
        pending.unlink()
        if state.get("depth", 1) > 1:
            _create(pending, {"depth": state["depth"] - 1})
        elif status and state.get("start"):
            _record(folder, source="codex", kind=kind, code=code, status=status, start=state["start"], stop=stamp)


if __name__ == "__main__":
    # Advisory only. A damaged event, permission error or old hook must never block a tool.
    try:
        if sys.argv[1:] == ["codex"]:
            _codex(Path(os.environ.get("SENLIN_TRACE_ROOT") or "out").expanduser().resolve(), json.load(sys.stdin.buffer))
    except Exception:
        pass
