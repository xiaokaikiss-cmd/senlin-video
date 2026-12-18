<!-- senlin-video 0.1.5 · Reuse unchanged assets and write Chinese remake prompts without duplicate translations -->
# senlin-video CLI reference

Give the agent a video and ask, “Prepare Seedance 2.5 prompts for the entire clip. Keep the actions, dialogue and camera moves.” It follows the [remake workflow](../../skills/rea-video/SKILL.md) and runs the local CLI. The project is called senlin-video. The command and skill directory keep the name `rea-video` for compatibility.

New tasks cover every shot by default, including live footage, screen recordings and stills. Several shots can share one prompt. **Your agent and its configured model perform the analysis. Seedance 2.5 specifies the prompt format. This workflow submits no video generation jobs.**

## Install and check the active copy

Use Python 3.10 or newer, FFmpeg and ffprobe. Installation downloads dependencies. Audio and text recognition may download models on first use. Network access, permissions and Python version can affect installation.

Skip the first two lines if you already have the repository open. Run the installer from its root. Git Bash works on Windows.

```bash
git clone https://github.com/xiaokaikiss-cmd/senlin-video.git
cd senlin-video
bash scripts/install_skill.sh
rea-video --version
rea-video doctor --skill-dir "./skills/rea-video" --json
```

The last line checks the repository copy. **To diagnose a particular window, pass the actual directory containing the SKILL.md that window read.** Without a path, `rea-video doctor` can list copies it finds but cannot tell which one the client loaded. Reopen the agent after updating the plugin or skill. The CLI and skill can be installed separately. Check any duplicates before changing them.

- Read `ready` for basic availability and `issues` for details. The check installs nothing and downloads no models. A ready installation may still lack optional OCR, transcription or speech segmentation files.
- If the command is missing, run `python -m rea_video.doctor` from the repository to inspect the source environment. To install manually into the active Python environment, run `python -m pip install -e ".[ocr,asr]"`. If optional packages fail, start with `python -m pip install -e .`.
- See [installation and troubleshooting](../../skills/rea-video/references/setup.md) for PowerShell, macOS and Linux instructions, skill links, updates and offline speech models. Recheck the installed `rea-video` command when finished.

## Quick start

Run these steps in sequence, leaving time for the agent to inspect the images, listen to audio and write prompts. Start with `rea-video memory` to check saved preferences. Use `rea-video COMMAND --help` for command options.

### 1. Start a task and inspect the preview

An agent that can view images starts with this command.

```bash
rea-video survey "ref.mp4" --no-vlm
```

Omit `-o` when starting a new task with `survey`, `decompose` or `stems`. The default folder is `out/date_time_video-name_random-id/`. Choose a different parent with `--out-root "parent folder"`. Save the returned `task_id`, `out` and `timing`. In the examples, replace `$OUT` with **the full out path returned in this window** and keep the quotes. Use it throughout the task. Each window needs its own folder, even with identical input names. Choosing the most recent directory could mix tasks.

While `status` is `waiting`, inspect `images` between the two `trace` calls. Follow `tasks` and write the answers to the files listed in `waiting`. Repeat until `done`.

```bash
rea-video trace "$OUT" start survey
# Inspect this round's images and save answers
rea-video trace "$OUT" stop survey
rea-video survey "ref.mp4" --no-vlm -o "$OUT"
```

### 2. Break down the clip and handle audio

```bash
rea-video decompose "ref.mp4" --no-vlm --lang en -o "$OUT"
```

- If you skipped the preview, omit `-o "$OUT"` to start a new task. The `--no-vlm` flag disables direct calls from the CLI to a separate vision model. The current agent can still review frames.
- If you explicitly configured and enabled an external vision model, you can instead start with `rea-video decompose "ref.mp4" --vlm --lang en`. It includes an automatic preview. Put `--env-file "config path"` before the subcommand to supply a configuration file.
- Add `--agent-audio` only if this session can pass local audio directly to the configured model. Reuse an existing valid whole-clip transcript first. If support is missing or uncertain, omit the flag for local SenseVoice. A model name or playback capability cannot confirm audio input.
- Keep analysis and review silent. Never open a player or record system sound. Track and effect previews are for manual use by the user only.

If `audio.status` is `waiting`, use the following steps. Resolve `audio.media` and `audio.answers` relative to the current task directory.

```bash
rea-video trace "$OUT" start audio
# Fill the template after hearing the full input. If unavailable or failed, leave heard=false and continue immediately.
rea-video trace "$OUT" stop audio
rea-video audio "$OUT"
```

Keep the template's `id`. After listening, set `heard=true` and add each line's `start` and `end` in seconds and its `text` to `lines`. Include `speaker` and `delivery` when audible. For confirmed silence or no dialogue, set `no_speech=true` and leave `lines` empty. Without a valid answer, the CLI tries local transcription. Mark tone as unconfirmed if all you have is subtitles or a transcript.

For `unavailable`, follow the returned instructions to restore missing packages, media or models, then run `rea-video audio "$OUT"` to retry audio alone. The default model cache is `~/.cache/rea-video/models`. Override it with `REA_VIDEO_MODELS`.

### 3. Review shots

If the agent can inspect images, use `storyboard.jpg`, the audio timeline, `VIDEO.md` and `video/timeline.md` with the [review guide](../../skills/rea-video/references/review.md). Check people, movement, framing, lighting, pacing, dialogue and transitions. State which details remain unverified.

```bash
rea-video review "$OUT"
rea-video trace "$OUT" start review
# Follow review_tasks.json, inspect the images and fill review_answers.json
rea-video trace "$OUT" stop review
rea-video apply-review "$OUT" --by agent
rea-video summary "$OUT/breakdown.json"
```

### 4. Draft and verify prompts

A format specified for this run takes priority, followed by the target in `remake/intent.yaml` or saved preferences. The default is Seedance 2.5. An existing task retains its saved mode. To explicitly switch it to whole-clip prompts in this format, use `rea-video plan "$OUT" --mode ai --model seedance-2.5` for the first planning command. When replacing people or products, follow the [workflow](../../skills/rea-video/SKILL.md) to add replacements and references to the existing task configuration.

```bash
rea-video trace "$OUT" start research
rea-video models seedance-2.5
# Check format, reference limits, duration and audio requirements
rea-video trace "$OUT" stop research
rea-video plan "$OUT"
rea-video trace "$OUT" start prompts
# Follow the drafts and references. Save final prompts by unit ID in remake/prompts.json.
rea-video trace "$OUT" stop prompts
rea-video plan "$OUT"
rea-video trace "$OUT" start verify
# Check shot coverage, reference order, motion continuity, dialogue and reported issues
rea-video trace "$OUT" stop verify
```

The first `plan` drafts the units. The agent writes final prompts in a file shaped like `{"G1":"First prompt","G2":"Second prompt"}` using the actual unit IDs. The second `plan` incorporates and checks them. Flag unfinished units and label drafts clearly. Reserve `--rewrite-prompts` for an explicitly requested rewrite through a configured external model.

### 5. Deliver the storyboard and timing report together

After success or failure, run this command if you have a task directory. It lists existing files and stops network sampling without repeating the analysis.

```bash
rea-video deliver "$OUT"
```

Share the returned paths for `report.html` (shots and plan), `storyboard.jpg`, `remake/prompts.json` and `timing.html`. Include the task ID, shot coverage, draft or completion status, elapsed time and slowest measured step. If an agent phase fails, close that phase first, for example with `rea-video trace "$OUT" stop review --failed`. Share the available timing report even when storyboard creation failed.

## Investigate slow, stalled or failed runs

Open the task's `timing.html`. If a command has yet to return JSON, check the startup message in that window for the task directory. Logs are under `timing/`.

```bash
rea-video timing "$OUT"
rea-video timing "A/timing.html" "B/timing.html"
```

| Question | Evidence to inspect |
| --- | --- |
| Which local step was slow? | Check timings, CPU use, available memory, free disk space and first-time downloads. The duration breakdown counts overlapping time once. |
| What happened between CLI commands? | Paired `trace` events time the preview, listening, review, research, prompt writing and verification. Unrecorded time stays unknown. |
| Did the service throttle requests? How long did tools take? | Inspect direct request durations, errors and retries. Client-side detail requires support and a separate [Codex or OpenCode setup](../../scripts/agent-trace.md). The installer leaves client tracing settings alone. |
| Is the delay on my network, VPN or service? | About every 30 seconds the sampler tries the default gateway, an available proxy and an identifiable service endpoint explicitly used by this task. Check error times, fluctuations and route changes. Sampling sends no video and makes no model calls. |

A 10-minute prompt-writing phase establishes the duration of that activity. Without client events, the fraction spent on model requests remains unknown. An HTTP 429 from the model endpoint confirms rate limiting. Check the measured wait separately. OpenCode request timing ends at response headers or failure, so streamed content may arrive later. One request cannot separate transmission, server queuing and computation.

Some gateways ignore probes. Reaching a local proxy tells you little about the VPN exit. A hidden endpoint, missing configuration, limited sampling support or prolonged inactivity may leave gaps. To investigate, keep the clip and settings fixed. Change just the network, then test a VPN route separately. Set `SENLIN_NETWORK_WATCH=0` before starting to disable sampling. Power loss, forced termination or an unwritable directory can leave incomplete logs. A missing end event alone cannot identify the cause.

**For team troubleshooting, share only that task's `timing.html`.** It can contain device information, clip metadata, a video fingerprint and timings. Keep the original video, environment files, chats, keys and the full task directory private.

## Other commands and options

| Purpose | Example |
| --- | --- |
| Inspect commands and preferences | `rea-video --help`, `rea-video prefs`, `rea-video memory` |
| Recognize captions and speech | Add `--ocr-lang en`, `ja` or `ko` to `decompose`. The default covers mixed Chinese and English. Use `--asr-lang bn` for Bengali speech. |
| Skip optional work | `--no-asr` disables local transcription, `--no-speakers` skips speaker separation and `--no-stems` skips audio separation. Use `--no-ocr` or `--no-packaging` to skip text recognition or editing layers. |
| Separate audio | `rea-video stems "ref.mp4"` saves tracks under the new task's `stems/` directory |
| Inspect a movement | `rea-video tiles "ref.mp4" --start 12.3 --end 13.1 --every 0.1 -o "$OUT/check.jpg"` |
| Print the shot report | `rea-video pdf "$OUT"` uses local Chrome, Chromium or Edge |
| Read structured output | See `breakdown.json` and the [VIDEO.md package](videomd.md) with `VIDEO.md` and `video/` |
