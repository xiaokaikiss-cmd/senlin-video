<!-- Updated project branding for senlin-video. -->

# The VIDEO.md package

Open `report.html` or `report.md` in the task folder to see the storyboard, remake plan and prompts. The **Timing and diagnostics** link at the top opens `timing.html` when available. If you move the task, keep the reports together with their referenced media.

Agents and programs can read `VIDEO.md` and `video/` one topic at a time. The format specification, examples and validator are available at [videomd/videomd](https://github.com/videomd/videomd).

## Read it layer by layer

1. Read the **card** at the top of `VIDEO.md` to identify the video, its duration and shot count.
2. Use the **overview and map** in the body to find the files you need. Each line of the map gives a path, token estimate, contents and purpose.
3. For a shot-by-shot remake, read `video/timeline.md` and match the `remake` field to the generation units in `video/remake.md`. One unit may cover several shots.
4. For details about one shot, open `video/shots/<id>.md` and the frames it references.

## What senlin-video puts in the package

| File | Contents |
|---|---|
| `VIDEO.md` | Video overview, story line, remake summary and map. Includes `source.sha256` when the source file is readable |
| `video/timeline.md` | One shot per line, with `story` narrative role, `seen` picture, `act` performance, `camera` movement, `transition`, `overlay` and `remake` unit when available |
| `video/content.md` | Content, structure, story line, dialogue and delivery |
| `video/cast.md` | Characters, scenes and props |
| `video/sound.md` | Voice, music, effects, beats, mixing and transcription status |
| `video/transcript.vtt` | Spoken lines and times when a valid transcript exists |
| `video/rhythm.md` | Shot lengths, change curve, cuts, transitions, key frames and changes in action |
| `video/look.md` | Shot sizes, framing, camera moves, lighting and grade |
| `video/packaging.md` | Timing and style of subtitles, styled text, stickers and picture-in-picture |
| `video/remake.md` | Steps, materials, acting, generation units and prompts. Planning uses the Seedance 2.5 prompt format by default and does not generate video |
| `video/shots/<id>.md` | Timing, camera, transitions, key frames and frame file paths, followed by the picture, action and any shot prompts |
| `breakdown.json`, `shots/`, `stems/`, `sfx/`, `packaging/`, `frames/`, `storyboard.jpg`, `audio.png` | Full data and media exported for this task |
| `timing.html` | Timing and diagnostics for the same task, when available |

Empty topics are omitted. Readers should handle the optional provenance, production method and probability fields being absent in this version.

## Commands

```bash
rea-video decompose ref.mp4 -o out/ref      # generates the package along with the breakdown
rea-video videomd out/ref                   # regenerates the package from breakdown.json
rea-video videomd out/ref --check           # validates against the VIDEO.md spec (uses the videomd package)
```

```python
import videomd
pkg = videomd.read("out/ref")   # {"card", "map", "timeline", "shots"}
```
