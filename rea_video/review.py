"""Build shot review tasks for a remake and merge an agent's visual observations.

A review does not require a production-method vote. Old answer files may still supply one.
"""
from __future__ import annotations

import re
import shlex
import time
from pathlib import Path

from .i18n import T
from .classify import LABELS
from . import aspects, narrative, performance
from .narrative import ROLE_GUIDE
from .plan import PROMPT_KEYS, SAVED_PROMPT_KEYS

PERF_TEMPLATE = {"who": "", "emotion": "", "intensity": "", "face": "", "body": "", "arc": [], "voice": "", "key": False, "move": "", "movers": 0, "full_body": None, "backdrop": ""}
AGENT_WEIGHT = 0.85  # agent answers are softened toward uniform before fusion
IMAGE_SOURCES = ("ai_image", "photo", "graphic", "screenshot", "unknown")
EDIT_KINDS = ("face_swap", "lip_sync", "restyle", "outfit_swap", "bg_replace", "object_edit", "beautify")
ASSET_KINDS = ("video_clip", "photo", "screenshot", "screen_recording", "product_photo", "logo")
SAVED_ASSET_KINDS = ASSET_KINDS + ("real_footage", "ai_image")

ASPECT_GUIDE = aspects.review_guide()

PERF_GUIDE = performance.GUIDE
INSTRUCTIONS = f"""逐镜核对复刻画面，把答案写入 review_answers.json。运行
  rea-video apply-review <输出目录> --by <你的名字>
把观察结果并入分镜和复刻报告。

先看 storyboard.jpg，再看每个镜头 images 里的 sheet（动作起止、转折、元素出入）。
需要细看时运行顶层的 zoom_cmd，把 {{start}} {{end}} {{id}} 换成该镜头的值。
priority=high 表示需要留意大幅度动作。没看过的镜头保留空白，apply-review 会跳过。

逐镜填写 description（主体、动作、场景、运镜；图形和动效画面写清图形元素是什么（粒子/渐变/图表/卡片/文字/矢量图形）、拼成什么形状、颜色、怎么动、文字和数字组件在哪。有 images.strip 关键帧条时结合各帧核对动效，例如"1–12：圆角图标卡片，依次弹入"）、embedded_assets（需要的参考素材，如截图、照片、片段或 Logo，填写 kind 和 description，kind 取 {"|".join(ASSET_KINDS)}）。
某个镜头其实是多刀合并的（暗底图形卡和暗底口播交替时，切点分数低容易被合成一个长镜头）就加 split_suggestion：
{{"cuts": [切点秒数], "note": "看到的交替结构"}}。非合并段留空。
画面里拍到了带字的东西（手机屏幕、包装、招牌）时填 overlay_text：这一镜后期加上去的字幕、花字、标注原文列表（画面本身的字不要写），报告会把其余 OCR 文字当成画面内容；没有这种情况就不填。
同一段成片在片中出现不止一次（开头先放一段成片当预告、结尾完整放；或中途回放），在较短的那一处填 same_clip_as：另一处的镜头号（整数），复刻时只生成一次；不是就不要填。
每镜填写 replication。image_prompt（复刻首帧的<PROMPT_LANG>图像提示词：景别、机位高度和俯仰角、主体在画面里的位置和朝向、主体，以及四维质感——①渲染介质［严格区分无描边 3D CG 光追硬表面/次表面渲染、真机实拍光学、2.5D 厚涂插画、2D 线稿平涂，严禁把无描边 3D CG 泛化写成二次元/插画］②材质微观肌理［皮肤纹理、织物经纬、金属磨损、流体植被细节］③光影反差［高反差暗调逆光、柔光漫射、轮廓高光］④镜头光学特征［前景遮挡失焦、大光圈散景光斑 Bokeh、边缘辉光 Bloom］；有人物时写首帧自然表情）、
video_prompt（复刻该镜头的<PROMPT_LANG>视频提示词：先看 sheet 关键帧首尾变化，再参考每镜实测 `motion` 字段里的 `camera_traj`、`net_zoom_pct` 与 `motion_regime`（camera_traj 只是线索：人物前后移动、手持晃动和漏检的切镜都会让它误报，和画面对不上时以画面为准），写清景别、机位角度、主体位置、动作过程、环境次级物理动态、结束状态与运镜方向幅度；推和拉不要写反；当 `motion_regime=anchored_pose` 时说明主体核心姿态与朝向保持锚定，动态来自 3D 视差运镜及风吹发丝衣摆/粒子流体/光影微动，足量写出真实次级物理张力但严禁凭空脑补转身、迈步或抬手等未发生的大幅肢体动作；当 `motion_regime=articulated_action` 时如实写清起止帧间的姿态变化轨迹与结束落幅；面部表情保持克制自然，只写想要的内容，不写否定句）、
motion_prompt（首帧/首尾帧模式下的<PROMPT_LANG>纯动态提示词：只写实测与可见的运动过程、次级物理动态、结束状态和运镜方向幅度，不重复描述首帧图里已有的外貌、场景和光线）。
这些提示词会被合并进「生成单元」的多镜头提示词，所以每镜只写这一镜的内容，统一的风格和场景描述写在 description 里即可。

写实镜头结合画面补充 aspects（景别、机位、光线、调色），纯图形或界面可以略过。
{ASPECT_GUIDE}
镜头的 aspects 和 performance 分别按顶层 shot_aspects_template 和 shot_performance_template 填写。
工具测得的景别、主光方向、软硬、色温、背景虚化见各镜头的 aspects。
答案顶层的 aspects 描述整片的机位、场景、整体布光、剪辑手法和视频形式。

有人在表演的镜头填 performance（表演和情绪；报告「表演与情绪」一节和生成单元的提示词都用它，复刻时表情、动作、语气靠它还原）。
看 sheet 里的关键帧（表情峰值、动作转折都在里面），表情变化快的镜头用 zoom_cmd 抽帧细看。语气和音色只按模型直接听到的声音写。无法直接听时沿用已有台词，语气和音色待确认。禁止播放分轨、音效或录制系统声音。
{PERF_GUIDE}

每个镜头再填 narrative（这个镜头在讲什么）：role 选它在叙事上的作用，point 用一句话写它讲的那一点（去掉具体的人和产品也成立的写法，
例如"用反常识的数字开场"而不是"说水豚每天睡 12 小时"）。先通读 storyboard.jpg 和每镜的 said（这一镜里的字幕；没有字幕时是语音识别听到的话，可能有同音错字）再填，作用是相对整片说的：
{ROLE_GUIDE}
报告会把它连成「叙事线」：复刻时保留这条线，把案例和素材换成自己的。

答案顶层的 story 写整片的一句话概述 summary、开头 hook 和需要复现的关键段落 highlights。
答案顶层的 cast 写整片的角色、场景和道具（看 storyboard.jpg 和各镜截图）：characters 每个主要角色一条（id 编号、name 称呼、kind person|animal|cartoon|avatar|product|other、
look 外观写到能据此再画出同一个角色、role 作用、voice 音色、shots 出场镜头号）；同一个角色在不同镜头要认成同一个。scenes 每个地点一条（id、where、when、look、shots）；
props 道具 / 商品 / Logo（name、note、shots）；style 整体视觉风格与调色（必须写清四要素：渲染介质［如无描边 3D CG 光追硬表面 vs 2.5D 插画 vs 2D 平涂 vs 实拍］、核心材质肌理、光影反差比、景深散景 Bokeh/辉光 Bloom 等光学特征）。

剪辑包装（tasks.packaging，有才做）：
- stickers：工具找到的贴纸 / 动图 / 画中画，看 image（贴纸截图）和 frame_cmd 抽的帧，在答案 packaging.stickers 里填
  is_overlay（true = 后期贴上去的；false = 画面本身的东西，例如 3D 里突然出现的物体）和 what（表情包 / GIF / emoji / 箭头 / 小窗里放的什么）。
- text：工具分好类的花字 / 标题 / 文字标注，分错了就在 packaging.text 里填 kind（subtitle / huazi / title / label / counter / scene；counter 是跳动的数字）。
- 工具漏掉的贴纸、动图，写进 packaging.missed：{{"t0": 秒, "t1": 秒, "what": "...", "where": "画面位置"}}。"""



def _tiles_cmd(video, t0: float, t1: float, every: float, out: str) -> str:
    """Shell-ready `rea-video tiles` command (paths quoted: file names often have spaces)."""
    return (f"rea-video tiles {shlex.quote(str(video))} --start {t0:.2f} --end {t1:.2f} --every {every:g} "
            f"-o {shlex.quote(out)}")

def _strip_glosses(d):
    """Measured aspect values carry a reader's gloss in brackets ("正面（光从镜头方向来…）"); the agent has the
    field guide in the instructions, so keep the value only."""
    if isinstance(d, dict):  # also drop empty values and the code twin of a readable field (support / support_zh)
        return {k: _strip_glosses(v) for k, v in d.items()
                if v is not None and f"{k}_zh" not in d and f"{k}_name" not in d}
    if isinstance(d, str):
        return re.sub(r"（[^（）]*）|\s\([^()]*\)", "", d).strip() or d
    return d


def build_tasks(breakdown: dict, out_dir: str) -> tuple[dict, dict]:
    """-> (tasks, empty answer template)."""
    from .dance import maybe_motion, move_of

    video = breakdown["source"]["path"]
    shots = []
    said: dict[int, str] = {}  # subtitles inside each shot: what the shot says, for its place in the story
    subs = [c for c in (breakdown.get("packaging") or {}).get("text_cues", []) if c.get("kind") == "subtitle" and c.get("text")]
    speech = (breakdown.get("speech") or {}).get("lines") or []
    spoken: dict[int, str] = {}
    for rec in breakdown["shots"]:
        idx = rec["index"]
        captions = " ".join(c["text"] for c in subs if rec["start"] <= (c["t0"] + c["t1"]) / 2 < rec["end"])[:160]
        heard = " ".join(ln["text"] for ln in speech if rec["start"] <= (ln["start"] + ln["end"]) / 2 < rec["end"])[:160]
        said[idx] = captions or heard
        if captions and heard:
            spoken[idx] = heard
    for rec in breakdown["shots"]:
        why = []
        if maybe_motion(rec, breakdown) and not move_of(rec):
            why = [T("长镜头、动作量大、有配乐少台词：如果大幅度的全身动作本身是看点（舞蹈、打斗、健身），填 performance.move / movers / full_body / backdrop", "long shot with big motion, music and few lines: if large full-body movement is the point (dance, fight, fitness), fill in performance.move / movers / full_body / backdrop")]
        feats = rec.get("features") or {}
        motion_facts = {k: feats[k] for k in ("camera", "camera_traj", "net_zoom_pct", "parallax_score", "motion_regime", "pose_change", "local_motion_ratio")
                        if feats.get(k) is not None}
        measured = {k: _strip_glosses(v["result"]) for k, v in (rec.get("aspects") or {}).items() if v.get("result")}
        shots.append({
            "id": rec["id"], "index": rec["index"], "start": rec["start"], "end": rec["end"], "duration": rec["duration"],
            "priority": "high" if why else "normal", "why": why,
            **({"motion": motion_facts} if motion_facts else {}),
            **({"aspects": measured} if measured else {}),
            # the sheet already holds the key frames; separate first / last frames would triple the image tokens
            **({"keyframes": [[k["t"], k.get("role", "")] for k in rec["keyframes"]]} if rec.get("keyframes") else {}),
            **({"said": said[rec["index"]]} if said.get(rec["index"]) else {}),
            **({"spoken": spoken[rec["index"]]} if rec["index"] in spoken else {}),
            "images": {"sheet": rec["assets"]["sheet"], **({"strip": rec["assets"]["strip"]} if rec["assets"].get("strip") else {})},
        })
    pack = breakdown.get("packaging") or {}
    pk_tasks, pk_answers = None, None
    if pack:
        sts = [st for st in pack.get("stickers", []) if st.get("bbox")]
        txt = [c for c in pack.get("text_cues", []) if c["kind"] not in ("subtitle",)]
        pk_tasks = {"stickers": [{"id": st["id"], "t0": st["t0"], "t1": st["t1"], "kind_zh": st["kind_zh"], "confidence": st.get("confidence"),
                                  "in_picture": bool(st.get("in_picture")), "image": st.get("image"), "bbox": st["bbox"],
                                  "frame_cmd": _tiles_cmd(video, st["t0"], st["t1"], 0.25, f"{out_dir}/check_{st['id']}.jpg")}
                                 for st in sts],
                    "text": [{"id": c["id"], "t0": c["t0"], "t1": c["t1"], "text": c["text"], "kind": c["kind"], "style": c.get("style_zh", "")}
                             for c in txt[:80]]}
        pk_answers = {"stickers": [{"id": st["id"], "is_overlay": None, "what": ""} for st in sts],
                      "text": [{"id": c["id"], "kind": ""} for c in txt[:80]], "missed": []}
    instructions = INSTRUCTIONS.replace("<PROMPT_LANG>", "英文" if breakdown.get("lang") == "en" else "中文")
    if spoken:
        pk_answers["subtitle_verbatim"] = None
        instructions += ("\n对照同一镜头的字幕 said 和原声转写 spoken，在 packaging.subtitle_verbatim 填写整片情况。"
                         "逐句跟随原话填 true，只摘关键词或短句填 false。混合、翻译或无法判断时留空。原声台词照原文保留。")
    if breakdown.get("lang") == "en":
        instructions += "\n\n报告语言是英文，description、replication 和其他自由文本都用英文写。"
    # run from the package directory: `tiles .` finds the video, so this file carries no local path
    tasks = {"instructions": instructions, "video": Path(str(video)).name, "storyboard": "storyboard.jpg",
             "zoom_cmd_cwd": "package root",
             "zoom_cmd": _tiles_cmd(".", 0, 0, 0.2, "check_ID.jpg")
             .replace("--start 0.00 --end 0.00", "--start {start} --end {end}").replace("check_ID.jpg", "check_{id}.jpg"),
             "shot_aspects_template": aspects.review_template(), "shot_performance_template": {**PERF_TEMPLATE, "arc": []},
             "shots": shots}
    if pk_tasks:
        tasks["packaging"] = pk_tasks
    # The two reusable shot templates live once in the task file. Keep each answer row short.
    video_aspects = aspects.review_template(video=True)
    video_aspects.get("camera", {}).pop("gear_guess", None)
    answers = {"by": "", "shots": [{"id": s["id"], "time": f"{s['start']:.2f}-{s['end']:.2f}",
                                     "description": "", "narrative": {"role": "", "point": ""}, "embedded_assets": [],
                                     "same_clip_as": None,
                                     "replication": dict.fromkeys(PROMPT_KEYS, ""),
                                     "aspects": {}, "performance": {}} for s in shots],
               "aspects": video_aspects,
               "story": {"summary": "", "hook": "", "highlights": [""]},
               "cast": {"style": "", "characters": [{"id": "A", "name": "", "kind": "", "look": "", "role": "", "voice": "", "shots": []}],
                        "scenes": [{"id": "S1", "where": "", "when": "", "look": "", "shots": []}], "props": [{"name": "", "note": "", "shots": []}]}}
    if pk_answers:
        answers["packaging"] = pk_answers
    return tasks, answers


def _clean_split(sp) -> tuple[dict | None, str | None]:
    """Optional reviewer note that a shot is really several cuts: {cuts: [秒], labels: [类别], note}. Malformed
    input is reported, not raised: the answers file is written by an agent and one bad field must not stop apply-review."""
    if not isinstance(sp, dict) or not sp.get("cuts"):
        return None, None
    cuts_in, labels_in = sp.get("cuts"), sp.get("labels") or []
    if not isinstance(cuts_in, list) or not isinstance(labels_in, list):
        return None, "split_suggestion 的 cuts / labels 要是列表"
    try:
        cuts = [float(c) for c in cuts_in]
    except (TypeError, ValueError):
        return None, "split_suggestion.cuts 里有不是数字的秒点"
    bad = [x for x in labels_in if x not in LABELS]
    if bad:
        return None, f"split_suggestion.labels 有未知类别 {bad}（可选：{', '.join(LABELS)}）"
    return {"cuts": sorted(cuts)[:12], "labels": list(labels_in)[:12], "note": str(sp.get("note", ""))[:300]}, None


def _clean(ans: dict, *, source_analysis: bool = True) -> tuple[dict | None, str | None]:
    # Compatibility with saved reviews. A blank vote is neutral and must not hide real observations.
    raw, soft = {}, {}
    probs = ans.get("label_probs") if source_analysis else None
    if probs:
        if not isinstance(probs, dict):
            return None, "label_probs 不是一个对象"
        bad = [k for k in probs if k not in LABELS]
        if bad:
            return None, f"未知类别 {bad}（可选：{', '.join(LABELS)}）"
        vals = {}
        for k in LABELS:
            try:
                vals[k] = max(0.0, float(probs.get(k, 0) or 0))
            except (TypeError, ValueError):
                return None, f"{k} 的概率不是数字"
        total = sum(vals.values())
        if total:
            raw = {k: round(v / total, 3) for k, v in vals.items()}
            soft = {k: AGENT_WEIGHT * v / total + (1 - AGENT_WEIGHT) / len(LABELS) for k, v in vals.items()}
    src = ans.get("image_source") if source_analysis and ans.get("image_source") in IMAGE_SOURCES else "unknown"
    rep_in = ans.get("replication") if isinstance(ans.get("replication"), dict) else {}
    rep = {k: rep_in[k].strip() for k in SAVED_PROMPT_KEYS
           if isinstance(rep_in.get(k), str) and rep_in[k].strip()}
    assets = []
    for e in ans["embedded_assets"] if isinstance(ans.get("embedded_assets"), list) else []:
        if isinstance(e, dict) and e.get("kind") in SAVED_ASSET_KINDS:
            assets.append({"kind": e["kind"], "description": str(e.get("description", "")),
                           "is_real_material": bool(e.get("is_real_material", e["kind"] != "ai_image"))})
    split, err = _clean_split(ans.get("split_suggestion"))
    if err:
        return None, err
    ev = ans.get("evidence")
    if isinstance(ev, str):  # a bare string would otherwise be listed one character per line (same as normalize_shot_result)
        ev = [ev] if ev.strip() else []
    elif not isinstance(ev, list):
        ev = []
    raw_same = str(ans.get("same_clip_as") or "").strip()
    m_same = re.fullmatch(r"(?:shot_)?0*(\d+)", raw_same, re.I)
    same_clip = int(m_same.group(1)) if m_same and int(m_same.group(1)) > 0 else None
    # Check cleaned values rather than truthy template objects (each empty shot has nested dictionaries).
    observation = {
        "description": ans["description"].strip() if isinstance(ans.get("description"), str) else "",
        "embedded_assets": assets, "replication": rep, "aspects": aspects.clean_answers(ans.get("aspects")),
        "split_suggestion": split, "narrative": narrative.clean(ans.get("narrative")),
        "performance": performance.clean(ans.get("performance")), "same_clip_as": same_clip,
        # Only the words added in post. Other OCR text belongs to the picture itself.
        "overlay_text": [x.strip() for x in ans["overlay_text"] if isinstance(x, str) and x.strip()]
                        if isinstance(ans.get("overlay_text"), list) else None,
    }
    if not soft and not any(observation.values()):
        return None, None
    observation.update(label_probs=soft, raw_probs=raw, image_source=src, evidence=[str(x) for x in ev][:8])
    if isinstance(ans.get("ai_edits"), list):
        observation["ai_edits"] = [{"kind": e["kind"], "evidence": str(e.get("evidence", ""))}
                                   for e in (ans.get("ai_edits") or []) if isinstance(e, dict) and e.get("kind") in EDIT_KINDS]
    return observation, None


def apply_answers(breakdown: dict, answers: dict, by: str | None = None) -> dict:
    """Store review answers and return which parts applied. Call finalize() afterwards."""
    applied, problems, changes, unanswered = [], [], [], []
    if not isinstance(answers, dict):  # the answers file is written by an agent: a wrong shape is reported, not raised
        problems.append("答案文件不是一个对象")
        answers = {}
    by = by or answers.get("by") or "agent"
    recs = {r["id"]: r for r in breakdown["shots"]}
    # Older saved reviews can contain votes. In prompt-only tasks, consume the
    # shot observations without treating a source vote as a completed review.
    source_analysis = (breakdown.get("intent") or {}).get("mode") != "ai"
    shots_in = answers.get("shots") or []
    if not isinstance(shots_in, list):
        problems.append("shots 不是一个列表，跳过")
        shots_in = []
    for ans in shots_in:
        if not isinstance(ans, dict):
            problems.append("有一条答案不是一个对象，跳过")
            continue
        sid = ans.get("id")
        try:
            known = sid in recs
        except TypeError:  # an id that is a list / dict cannot be looked up
            problems.append(f"{sid!r}: 镜头 id 不是字符串")
            continue
        if not known:
            problems.append(f"{sid}: 没有这个镜头")
            continue
        clean, err = _clean(ans, source_analysis=source_analysis)
        if err:
            problems.append(f"{sid}: {err}")
            continue
        if clean is None:
            unanswered.append(sid)
            continue
        clean["_by"] = by
        rec = recs[sid]
        before = (rec.get("base") or {}).get("label")
        rec["review"] = clean
        applied.append(sid)
        changes.append((sid, before))
    pk_applied: dict = {}
    pk = answers.get("packaging")
    if isinstance(pk, dict) and breakdown.get("packaging"):
        kinds = ("subtitle", "huazi", "title", "label", "counter", "scene")
        pk_data = breakdown["packaging"] if isinstance(breakdown["packaging"], dict) else {}
        sticker_ids, text_ids = ({str(c["id"]) for c in rows if isinstance(c, dict) and "id" in c} if isinstance(rows, list) else set()
                                 for rows in (pk_data.get("stickers"), pk_data.get("text_cues")))
        clean_pk = {"stickers": {}, "text": {},
                    "missed": [m for m in pk.get("missed") or [] if isinstance(m, dict) and "t0" in m], "by": by}
        for a in pk.get("stickers") or []:
            if not isinstance(a, dict) or not isinstance(a.get("is_overlay"), bool):
                continue
            if "id" not in a:
                problems.append("有一条贴纸答案没有 id，跳过")
                continue
            aid = str(a["id"])
            if aid not in sticker_ids:
                problems.append(f"{aid}: 没有这个贴纸")
                continue
            clean_pk["stickers"][aid] = {"is_overlay": bool(a["is_overlay"]), "what": str(a.get("what", ""))[:80]}
        for a in pk.get("text") or []:
            if not isinstance(a, dict) or a.get("kind") not in kinds:
                continue
            if "id" not in a:
                problems.append("有一条包装文字答案没有 id，跳过")
                continue
            aid = str(a["id"])
            if aid not in text_ids:
                problems.append(f"{aid}: 没有这个包装文字")
                continue
            clean_pk["text"][aid] = a["kind"]
        if clean_pk["stickers"] or clean_pk["text"] or clean_pk["missed"]:
            breakdown["packaging"]["review"] = clean_pk
            pk_applied = {k: len(clean_pk[k]) for k in ("stickers", "text", "missed") if clean_pk[k]}
        if isinstance(pk.get("subtitle_verbatim"), bool) and (breakdown.get("speech") or {}).get("lines"):
            pk_data["subtitle_verbatim"] = pk["subtitle_verbatim"]
            pk_applied["subtitles"] = 1
    video_applied: list[str] = []
    st = answers.get("story") if isinstance(answers.get("story"), dict) else {}
    story = {"summary": str(st.get("summary") or "").strip()[:200], "hook": str(st.get("hook") or "").strip()[:200],
             "highlights": [str(x).strip()[:200] for x in (st.get("highlights") or []) if str(x).strip()][:5]}
    if any(story.values()):
        story["by"] = by
        breakdown["review_story"] = story
        video_applied.append("story")
    whole = aspects.clean_answers(answers.get("aspects"), video=True)
    if whole:
        breakdown["review_aspects"] = whole
        video_applied.append("aspects")
    from .entities import clean_cast

    cast = clean_cast(answers.get("cast"))
    if cast:
        cast["by"] = by
        breakdown["review_cast"] = cast
        video_applied.append("cast")
    breakdown.setdefault("analysis", {})["review"] = {"by": by, "shots": len(applied), "of": len(breakdown["shots"]),
                                                       "time": time.strftime("%Y-%m-%d %H:%M"), "problems": problems}
    return {"applied": applied, "problems": problems, "unanswered": unanswered, "before": dict(changes),
            "packaging": pk_applied, "video": video_applied}
