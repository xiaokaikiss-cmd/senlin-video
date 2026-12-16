<!-- Updated project branding for senlin-video. -->

# VIDEO.md 拆片包

在本次任务目录打开 `report.html` 或 `report.md`，可以查看分镜、复刻方案与提示词。任务生成 `timing.html` 后，分镜报告顶部就有「查看耗时与诊断报告」入口。移动任务时，请把这些文件与它们引用的素材保存在同一个任务目录中。

`VIDEO.md` 和 `video/` 供智能体及程序按需读取。开放格式的规范、示例和校验器见 [videomd/videomd](https://github.com/videomd/videomd)（[中文](https://videomd.github.io/videomd/zh/)）。

## 逐层读

1. 先读 `VIDEO.md` 顶部的**卡片**，核对视频内容、时长和镜头数。
2. 从正文的**概览和地图**找到需要的文件。地图每行列出路径、预计 token 数、内容和用途。
3. 要逐镜复刻时，读 `video/timeline.md`，用 `remake` 对照 `video/remake.md` 里的生成单元。同一单元可能覆盖多个镜头。
4. 要核实具体镜头时，打开 `video/shots/<编号>.md` 和它引用的帧图。

## senlin-video 写进包里的内容

| 文件 | 内容 |
|---|---|
| `VIDEO.md` | 视频概览、叙事线、复刻概要和地图。原文件可读时也记录 `source.sha256` |
| `video/timeline.md` | 一行一镜，按需包含 `story` 叙事作用、`seen` 画面、`act` 表演、`camera` 运镜、`transition` 转场、`overlay` 叠加层、`remake` 复刻单元 |
| `video/content.md` | 内容与结构、叙事线、台词、语气 |
| `video/cast.md` | 角色、场景、道具 |
| `video/sound.md` | 人声、配乐、音效、节拍、混音、语音识别状态 |
| `video/transcript.vtt` | 有有效转写时提供台词及时间点 |
| `video/rhythm.md` | 镜头时长、画面变化曲线、切点与转场、每镜关键帧及动作变化 |
| `video/look.md` | 景别、构图、运镜、光线和调色 |
| `video/packaging.md` | 字幕、花字、贴纸、画中画的时间和样式 |
| `video/remake.md` | 复刻步骤、素材、表演、生成单元和提示词。默认按 Seedance 2.5 格式编排，写方案时不生成视频 |
| `video/shots/<编号>.md` | 时间、运镜、转场、关键帧和帧图路径。正文含画面、动作及已有的单镜提示词 |
| `breakdown.json`、`shots/`、`stems/`、`sfx/`、`packaging/`、`frames/`、`storyboard.jpg`、`audio.png` | 完整数据及本次任务实际导出的媒体文件 |
| `timing.html` | 本任务的耗时与诊断报告（可用时） |

空的主题文件不会生成。读取程序应把 VIDEO.md 规范中的制作方式、来源和概率视为可选字段，本版本省略这些鉴定字段。

## 命令

```bash
rea-video decompose ref.mp4 -o out/ref      # 拆解时一起生成拆片包
rea-video videomd out/ref                   # 从 breakdown.json 重新生成拆片包
rea-video videomd out/ref --check           # 按 VIDEO.md 规范校验（用的是 videomd 包）
```

```python
import videomd
pkg = videomd.read("out/ref")   # {"card", "map", "timeline", "shots"}
```
