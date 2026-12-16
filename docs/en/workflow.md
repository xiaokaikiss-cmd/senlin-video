<!-- Installation and repository links updated for senlin-video. -->

# English workflow

This guide goes from install to a remake plan in English. For every command and flag, see the [CLI reference](cli.md).

## 1. Install

You need Python ≥ 3.10 and ffmpeg (macOS: `brew install ffmpeg`; Ubuntu: `apt install ffmpeg`).

```bash
pip install "rea-video[ocr] @ git+https://github.com/xiaokaikiss-cmd/senlin-video.git"
rea-video --help
```

From a clone, `bash scripts/install_skill.sh` installs the CLI and links the skill into your agent directories.

**Windows** (without Git Bash, do these steps by hand):

```powershell
winget install Gyan.FFmpeg     # or: choco install ffmpeg; then open a new terminal
git clone https://github.com/xiaokaikiss-cmd/senlin-video.git; cd senlin-video
pip install ".[ocr]"
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\rea-video" -Target "$PWD\skills\rea-video"
```

`Junction` doesn't need administrator rights. `rea-video pdf` looks for Chrome or Edge under `Program Files` or `%LOCALAPPDATA%`. If yours is elsewhere, set `REA_CHROME`.

Common setup problems:

| Problem | What to do |
|---|---|
| Windows: `requires a different Python: 3.8.10 not in '>=3.10'` | Run `py -0p` to list versions, then `py -3.12 -m pip install ".[ocr]"`. If `rea-video` isn't found afterwards, run `py -3.12 -m rea_video` |
| `externally-managed-environment` | Don't use `--break-system-packages`. Run `pipx install "rea-video[ocr] @ git+https://github.com/xiaokaikiss-cmd/senlin-video.git"` or `bash scripts/install_skill.sh` |
| No matching `onnxruntime` package | Use Python 3.10–3.14: `pipx install --python python3.12 "rea-video[ocr] @ git+https://github.com/xiaokaikiss-cmd/senlin-video.git"` or `PYTHON_BIN=python3.12 bash scripts/install_skill.sh` |
| `opencv-python` conflicts with the headless build after a manual `[ocr]` install on Python ≤ 3.12 | `pip uninstall -y opencv-python && pip install --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"` |

Optional local speech recognition gives you timed spoken lines when a video has no burned-in subtitles:

```bash
pip install "rea-video[ocr,asr] @ git+https://github.com/xiaokaikiss-cmd/senlin-video.git"
```

## 2. Switch to English

```bash
rea-video prefs lang en
```

This makes English the default for reports, CLI help and common errors. To get English help and errors without saving a preference, set `REA_VIDEO_LANG=en` instead. That variable doesn't change the report language, so also pass `--lang en` to `decompose`.

What stays the same in English mode:

- **Source text.** Original captions, spoken lines and other quoted text stay in the language of the video.
- **JSON keys.** Schema keys don't change. Fields such as `*_zh` in `breakdown.json` keep their names, and their content follows the report language.

## 3. Decompose

Start a new task without `-o`. The tool creates `out/YYYYMMDD_HHMMSS_video-name_random-id/`. To change the parent directory, add `--out-root "My analyses"` to the first command. Each task still gets its own folder.

Choose one route. The first JSON result gives you `task_id`, the absolute directory path in `out` and the path to `timing.html` in `timing`. Replace `$OUT` in every later example with that task's `out` value and keep the quotes. Reserve `-o` for scripts that need an exact location or to resume an existing task. Never share one output directory between simultaneous tasks or guess which one is yours by its timestamp.

Use the current agent with the video, frames, audio or text it can actually process. You can start without choosing another provider. If audio is unavailable, identify the transcript or signal measurements as your evidence and leave tone of voice unconfirmed.

**With an external vision model (VLM)**, `decompose` handles the survey automatically. Use this route only if you have explicitly enabled and configured it.

```bash
rea-video decompose "ref.mp4" --vlm --lang en
```

You can also store settings in a file and pass `rea-video --env-file "path/to/.env" decompose "ref.mp4" --vlm --lang en`.

**With an agent that can view images**, run the first survey, save its `out` path, then answer each round in that folder.

```bash
rea-video survey "ref.mp4" --no-vlm
# After each round of answers, repeat the next line until status is done.
rea-video survey "ref.mp4" --no-vlm -o "$OUT"
rea-video decompose "ref.mp4" --no-vlm -o "$OUT" --lang en
```

**For local analysis alone**, run `rea-video decompose "ref.mp4" --no-vlm --lang en`.

After decomposition, run `rea-video summary "$OUT/breakdown.json"`. Check the `VLM` line. `ok` means it worked, `partial` means some shots got results, `failed` or `not_configured` means the run is the same as having no VLM, and `off` means it wasn't requested.

If subtitles are English only, add `--ocr-lang en`. If they are Japanese or Korean, add `--ocr-lang ja` or `--ocr-lang ko`. For Bengali speech, add `--asr-lang bn`.

## 4. Review and apply

The tool measures pixels, and some labels need someone to look at the frames. An agent that can read images can do this without a VLM:

```bash
rea-video review "$OUT"
# fill in "$OUT/review_answers.json" using the tasks and images in "$OUT/review_tasks.json"
rea-video apply-review "$OUT" --by your-name
rea-video summary "$OUT/breakdown.json"
```

- Write `evidence`, `description` and prompts in English.
- Leave `label_probs` as `{}` for shots you didn't look at. They are skipped.
- Answers are merged with the measurements instead of replacing them, so strong evidence such as frame rate and AIGC labels still counts.
- Check shots marked as disputed first, and confirm that any evidence a VLM cites is really visible.
- If you can't view the images, don't override the tool's production-method labels. List uncertain shots instead.
- If you forgot `--lang en`, run `rea-video apply-review "$OUT" --lang en`. Report text is regenerated, and descriptions and prompts already written by a VLM keep their language.

To correct a single shot and have the tool remember it:

```bash
rea-video correct "$OUT" --shots 3 --label still_motion --note "This is a slow zoom on a photo"
```

## 5. Read the report

If a run seems stuck, use `rea-video timing "$OUT"` to check its last recorded step. Find the directory in the startup message if the command has yet to return JSON. For comparisons, share only the task’s `timing.html`. See the [timing guide](cli.md#investigate-slow-stalled-or-failed-runs).

Open `$OUT/report.html`, or make a PDF with `rea-video pdf "$OUT"` (needs Chrome, Chromium or Edge). The report starts with the verdict, then covers content and structure, characters and scenes, sound, shooting and editing, packaging, the remake plan, the shot list and uncertain points.

Treat "to be confirmed" as a real answer: the tool couldn't settle that point. Machine-transcribed speech is not proofread. Agents should read `VIDEO.md` and `video/` instead of the full `breakdown.json`; see [videomd.md](videomd.md). For what each label means, see [what-it-detects.md](what-it-detects.md).

## 6. Plan a remake

The current agent analyzes the video. The remake target controls how the prompts are written. Here is an example of `$OUT/remake/intent.yaml`.

```yaml
model: seedance-2.5
generate: ai           # ai (default): generate only AI shots; all: generate every shot
swaps:
  - from: the original lipstick
    to: my insulated bottle
    image: /absolute/path/product.jpg
```

Then build the plan:

```bash
rea-video models                 # list models
rea-video models seedance-2.5    # prompt format and key-frame needs for one model
rea-video plan "$OUT"
```

`plan` uses your explicit target, then the task configuration, then the model saved with `rea-video prefs engine <id>`. If none is set, it uses the Seedance 2.5 prompt format only. Call counts are estimates. Neither analysis nor planning invokes a video generation model. Draft prompts are in the report. Write the final ones to `$OUT/remake/prompts.json` as `{"G1": "..."}` and run `plan` again until its checks pass.

If you want to generate video with Capsule Cinema, preview the jobs first. The commented `remake-run` command submits billable jobs. Run it only after the user explicitly approves generation and the cost.

```bash
rea-video prefs capsule_root /path/to/capsule-cinema
rea-video remake-plan "$OUT/breakdown.json"
rea-video remake-run "$OUT/remake/jobs.json" --dry-run
# rea-video remake-run "$OUT/remake/jobs.json"  # billed model calls
# rea-video assemble "$OUT/breakdown.json" "$OUT/remake/results.json" --overlays  # after generation
```

`rea-video remake "$OUT"` also needs Capsule Cinema. It rebuilds still shots, cuts in any finished clips, uses the source as a placeholder for the rest, and writes per-shot progress to `remake/status.md`. Add your own clips to `remake/mine.json` as `{"results": {"<shot number>": {"video": "/absolute/path.mp4"}}}` and run it again.

Other shot types:

- **Code-rendered shots:** have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild them in code, optionally on HyperFrames or Remotion, or run `rea-video code-remake "$OUT"` for a quick draft.
- **Dance and action shots:** run `rea-video drive "$OUT"`, generate from the driving videos, then run `rea-video drive "$OUT" --join`.

Remake options:

| Option | What it is | Requirements |
|---|---|---|
| [capsule-cinema](https://github.com/JuneYaooo/capsule-cinema) | Open-source local generation pipeline that works directly with `remake-plan` and `remake-run` | Local setup with your own models and keys; billed per model call |
| [ChatCut](https://chatcut.io/) | AI video editor with desktop (macOS / Windows) and web versions that can remake a reference video on one timeline | Account required, no model setup. Regular editing uses your existing agent subscription; generating AI video or images needs a ChatCut membership and uses credits; remaking a reference video needs the desktop version |
| Rebuild in code | A strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) writes the animation code for code-rendered and motion-graphics shots; open-source frameworks such as [HyperFrames](https://github.com/heygen-com/hyperframes) and [Remotion](https://www.remotion.dev) can help | Billed by the model or agent subscription you use; the frameworks are free (Remotion needs a licence for company use) and need Node.js |
| Do it yourself | Shoot and edit yourself, or generate by hand on another platform, following the report's shooting plan and shot list | senlin-video is free. Other platforms set their own fees. |

More detail: [replicate.md](replicate.md), [capsule-cinema.md](capsule-cinema.md).
