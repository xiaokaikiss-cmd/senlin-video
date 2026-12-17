"""Bind final unit prompts to the assets in the last compiled plan."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from uuid import uuid4

from .entities import cast
from .util import write_json


def asset_key(value) -> str:
    label = re.sub(r"^原片(?:中|里)?的?", "", str(value or "").strip()).strip().casefold()
    return {"女主角": "女主", "男主角": "男主"}.get(label, label)


def _image_hash(path: str) -> str:
    # Read a local asset once per pass, even if it occurs in every unit.
    if path.startswith(("\\\\", "//")):
        return "remote"
    try:
        if not Path(path).is_file():
            return "missing"
        digest = hashlib.sha256()
        with Path(path).open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        return digest.hexdigest()
    except (OSError, ValueError):
        return "unreadable"


def _assets(b: dict, intent: dict, hashes: dict) -> list[dict]:
    swaps = intent.get("swaps") or []
    if not swaps:
        return []
    catalog = cast(b)
    result = []
    number = 0
    for swap in swaps:
        key = asset_key(swap.get("from"))
        matches = [item.get("shots") or []
                   for group, fields in (("characters", ("id", "name", "role")), ("props", ("name",)),
                                         ("scenes", ("id", "where")))
                   for item in catalog.get(group) or []
                   if key and any(asset_key(item.get(f)) == key for f in fields)]
        # With no reliable shot list, a swap could apply anywhere.
        shots = sorted(set().union(*matches)) if matches and all(matches) else []
        asset = {**swap, "shots": shots}
        path = swap.get("image")
        if path:
            number += 1
            if path not in hashes:
                hashes[path] = _image_hash(path)
            asset.update(tag=number, sha256=hashes[path])
        result.append(asset)
    return result


def _bindings(unit: dict, assets: list[dict], text: str) -> list[dict]:
    """Include explicit dependencies in a final prompt, even outside the cast list."""
    shots = set(unit.get("shots") or [])
    tags = set(re.findall(r"(?:图片|image)\s*(\d+)", text, re.I))
    return [{k: v for k, v in a.items() if k != "shots"} for a in assets
            if not shots or not a["shots"] or shots.intersection(a["shots"])
            or (a.get("to") and a["to"].casefold() in text.casefold())
            or str(a.get("tag")) in tags]


def _changes(b: dict, units: list[dict], intent: dict, saved: dict) -> tuple[list[dict], set[str]]:
    """Compare the same text against both bindings. Old plans have intent but no file hashes."""
    from .generation import _adapt_owner

    hashes = {}
    current = _assets(b, intent, hashes)
    old = b.get("production_plan") or {}
    if not old:
        return current, set()
    previous = old.get("prompt_assets")
    if previous is None:
        previous = _assets(b, old.get("intent") or {}, hashes)
    prior = {u["id"]: u for u in old.get("units") or []}
    changed = set()
    for u in units:
        uid = u["id"]
        before = prior.get(uid) or {}
        text = (old.get("prompts") or {}).get(uid) or saved.get(uid, "")
        actions = [a for a in intent.get("adapt") or []
                   if a.get("at") is None or _adapt_owner(units, a["at"]) is u]
        if (intent.get("error") or _bindings(before, previous, text) != _bindings(u, current, text)
                or (before.get("adapt") or []) != actions
                or ((previous or current) and before.get("shots") != u.get("shots"))):
            changed.add(uid)
    return current, changed


def pending_units(b: dict, out: Path, saved: dict) -> list[str]:
    """Read-only check for delivery/export, including edits made since the last plan."""
    from .generation import INTENT_FILE, load_intent

    plan = b.get("production_plan") or {}
    intent = load_intent(out) if (out / INTENT_FILE).is_file() else plan.get("intent") or {}
    units = plan.get("units") or []
    _, changed = _changes(b, units, intent, saved)
    changed.update(plan.get("prompt_review") or {})
    changed.update(uid for uid, retired in (plan.get("retired_prompts") or {}).items()
                   if saved.get(uid) and _text_id(saved[uid]) in retired)
    return [u["id"] for u in units if u["id"] in changed]


def _text_id(text: str) -> str:
    return hashlib.sha256("".join(text.split()).encode("utf-8")).hexdigest()


def _archive(out: Path, uid: str, text: str, old: dict) -> None:
    record = {"unit": uid, "prompt": text, "swaps": (old.get("intent") or {}).get("swaps", [])}
    data = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
    folder = out / "remake" / "prompt-history"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (hashlib.sha256(data.encode("utf-8")).hexdigest() + ".json")
    try:
        with path.open("x", encoding="utf-8") as f:
            f.write(data)
    except FileExistsError:
        pass


def _read_review(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def bind_prompts(b: dict, out: Path, plan: dict, saved: dict) -> dict:
    """Leave prompts.json editable. A repeated plan must never promote an unreviewed draft."""
    old = b.get("production_plan") or {}
    units = plan.get("units") or []
    plan["prompt_assets"], changed = _changes(b, units, plan["intent"], saved)
    previous = old.get("prompt_review") or {}
    review = dict(previous)
    retired = {uid: set(values) for uid, values in (old.get("retired_prompts") or {}).items()}
    path = out / "remake" / "prompt-review.json"
    checklist = _read_review(path) if previous else {}
    for uid in changed:
        text = (old.get("prompts") or {}).get(uid) or saved.get(uid)
        if text:
            _archive(out, uid, text, old)
            key = _text_id(text)
            retired.setdefault(uid, set()).add(key)
            review[uid] = {"text": key, "revision": uuid4().hex}
        elif uid in review:
            review[uid] = {**review[uid], "revision": uuid4().hex}
    active = {}
    for u in units:
        uid = u["id"]
        text = saved.get(uid)
        if not text:
            continue
        key = _text_id(text)
        if key in retired.get(uid, ()):
            # Pasting an older file back must not silently revive a retired prompt.
            if (review.get(uid) or {}).get("text") != key:
                compiled = (old.get("prompts") or {}).get(uid)
                if compiled:
                    _archive(out, uid, compiled, old)
                review[uid] = {"text": key, "revision": uuid4().hex}
            # Swapping an image can leave a valid prompt word-for-word identical.
            # Only an explicit check of this unit's current revision can keep it.
            mark = checklist.get(uid)
            if (not isinstance(mark, dict) or mark.get("reviewed") is not True
                    or mark.get("revision") != review[uid]["revision"]):
                continue
            retired[uid].discard(key)
        review.pop(uid, None)
        active[uid] = text
    if previous or review:
        current = {u["id"]: {"shots": u.get("shots"), "reviewed": False,
                             "revision": review[u["id"]]["revision"]}
                   for u in units if u["id"] in review}
        if current != checklist:
            write_json(path, current)
    plan["prompt_review"] = review
    plan["retired_prompts"] = {uid: sorted(keys) for uid, keys in retired.items() if keys}
    plan["prompts"] = active
    return {k: v for k, v in saved.items() if k not in review}
