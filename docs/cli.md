<!-- Installation and repository links updated for senlin-video. -->

# 命令行参考

平时不需要手敲这些命令：把仓库和视频交给 agent，它会按 [SKILL.md](../skills/rea-video/SKILL.md) 调用。这里留给想自己跑、或者想看 agent 在做什么的人。

## 安装

为兼容已有脚本，senlin-video 的命令、技能名和插件标识沿用 `rea-video`。

需要 Python ≥ 3.10 和 ffmpeg（macOS：`brew install ffmpeg`；Ubuntu：`apt install ffmpeg`）。

```bash
git clone https://github.com/xiaokaikiss-cmd/senlin-video.git && cd senlin-video
pip install -e ".[ocr]"          # numpy / opencv / pillow / pyyaml / onnxruntime + 可选 OCR
rea-video --help
bash scripts/install_skill.sh    # 可选：装 CLI 并把 skill 链接到 ~/.claude/skills、~/.codex/skills、~/.agents/skills
```

手动装了 `[ocr]` 时，OCR 依赖会再装一套 `opencv-python`，和 senlin-video 用的 `opencv-python-headless` 抢同一个 `cv2` 目录。装完跑一次：
`pip uninstall -y opencv-python && pip install --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"`（`install_skill.sh` 会自动做）。

Claude Code 也可以按插件装 skill（CLI 仍需 `pip install`，skill 第一步会检查）：

```text
/plugin marketplace add xiaokaikiss-cmd/senlin-video
/plugin install rea-video@senlin-video
```

首次拆解会自动下载约 67 MB 的人声分离模型（`~/.cache/rea-video/models`）。一条 30 秒视频不开 VLM 约 1 分钟出结果。

装好 skill 后，在 Claude Code / Codex / zcode 里直接说"帮我拆解这条视频 xxx.mp4，看看是不是 AI 做的"即可，agent 会按 [SKILL.md](../skills/rea-video/SKILL.md) 的流程跑：先看记忆 → 拆解 → 看图复核 → 按模板交付。

## 快速开始

**每个任务一个目录。** 首次运行 `decompose`、`survey` 或 `stems` 时省略 `-o`，默认新建 `out/YYYYMMDD_HHMMSS_视频名_随机编号/`。要换保存位置，加 `--out-root "我的视频分析"`，每个新任务仍有独立子目录。脚本需要指定确切目录或续跑同一任务时才用 `-o`。多个窗口不要共用同一个 `-o`。

用当前智能体分析它能处理且已收到的视频、图片、音频或文字，无需另选服务商。没有音频时，注明依据是转写、字幕或信号测量，语气待确认。只有明确启用并配置外接 VLM 时才使用它。

下面前三种方式选一种。首次返回的 JSON 中，`task_id` 是任务编号，`out` 是自动分配的绝对路径，`timing` 指向耗时报告。把下文的 `$OUT` 换成本任务的 `out` 实际路径，保留引号。重试和后续操作都沿用它，别按时间找最新目录。

```bash
# 1. 只做本地分析
rea-video decompose "ref.mp4" --no-vlm

# 2. 使用已启用的外接 VLM，自动完成预览
rea-video decompose "ref.mp4" --vlm
#    沿用已配置的 GEMINI_API_KEY 或 REA_VLM_BASE_URL、REA_VLM_API_KEY、REA_VLM_MODEL
#    配置也可以放在文件里：rea-video --env-file "配置文件路径" decompose "ref.mp4" --vlm
#    VLM 调用全部失败时不会中断，报告和 `rea-video summary` 的 "VLM:" 一行会写明"全部调用失败，等同未开"

# 3. 让能看图的 agent 完成预览。首次运行后记下 out
rea-video survey "ref.mp4" --no-vlm
#    每轮填完答案后带上 -o 继续，直到 status 为 done
rea-video survey "ref.mp4" --no-vlm -o "$OUT"
rea-video decompose "ref.mp4" --no-vlm -o "$OUT"

# 拆解完成后，可查看摘要、打开报告或让 agent 逐镜复核
rea-video summary "$OUT/breakdown.json"
open "$OUT/report.html"  # macOS，其他系统可直接双击文件
rea-video review "$OUT"
rea-video apply-review "$OUT" --by zcode   # agent 填完答案后并入结论和报告

# 用户纠正和偏好会被记住（存在 ~/.rea-video，可用 REA_VIDEO_HOME 改位置）
rea-video correct "$OUT" --shots 3 --label still_motion --note "这是定格动画"
rea-video prefs --note "报告尽量短"
rea-video memory

# 只剥离声音：stems/original.wav（原声）、vocals.wav（人声干声）、music.wav（配乐）、effects.wav（音效）
rea-video stems "ref.mp4"
```

分轨用两个模型，都在本机 CPU 上跑，第一次用时自动下载到 `$REA_VIDEO_MODELS`（默认 `~/.cache/rea-video/models`）：

- 人声和配乐：UVR MDX-Net Inst HQ 3（约 67 MB）。
- 说话人（装了 `rea-video[asr]` 才做）：pyannote segmentation 3.0 + 3D-Speaker CAM++（共约 35 MB）。两个以上的人说话时，每人一条 `stems/voice_S1.wav`…，台词带上是谁说的。
- 音效：BandIt v2 多语种版（约 149 MB；Watcharasupat、Wu、Orife，[arXiv 2407.07275](https://arxiv.org/abs/2407.07275)，权重为 CC BY-SA 4.0），把声音拆成对白、音乐、音效三轨，取音效轨。报告里的音效从这一轨找，试听片段也从这一轨剪，听不到人声和配乐。速度约为音频时长的 1.5 倍；模型下载不了时，退回到在混音上找音效。

分轨和文字识别的模型各用几个线程，按机器自动定：苹果芯片用性能核数，其他机器用物理核数，不超过本进程能用的核数（容器限核也算），最多 8 个；要手动指定就设 `REA_VIDEO_THREADS`。线程数对结果的影响在 16 位音频的精度以下，可以忽略。

输出示例（混合片）：

```
结论：混合制作：代码/模板渲染 59% + AI 生成视频 41%；叠加层：字幕、标题（代码/剪辑软件合成）
#1 00:00.000 1.38s 代码/模板渲染 → R01 Remotion 重建
#2 00:01.375 2.50s AI 生成视频（24fps 源、无传感器噪声…）→ R07 首尾帧生成（capsule-cinema）
...
```

## 分析慢、卡住或报错时怎么查

照常分析。启动时看终端中的「耗时报告」，双击这个任务目录下的 `timing.html`。运行中网页约每 15 秒刷新，完成或报错后重新打开同一个文件。每条分析命令还会在 `timing/` 下单独保存一份 `.jsonl` 日志。任务目录或日志目录无法写入时，诊断可能缺失，程序会继续执行原流程。

- **进度**。本机按镜头计数，模型按任务计数。一个任务可能代表一组镜头、运镜或整片，结束的任务中也可能有失败项。没有可靠总数时只显示记录到的步骤。等待智能体看图期间，程序没有新的进度，下一条命令开始时继续记录。
- **意外退出**。如果「记录至」一直不变，请看终端是否已退出。断电或强制关闭时网页可能比日志早一个刷新周期。下面的命令会读到最后一条写完的记录，无法从缺失的结束标记推断退出原因。
- **先看总览，再查细节**。“时间花在哪”把重叠的时间只计一次。“每一步用了多久”可展开查看每个镜头、本机能观测到的请求和下载。收到响应前的耗时包括连接、上传、服务排队和处理。程序无法单独测出智能体内部的推理耗时。

```bash
# 还没返回 JSON 时，用本窗口启动时打印的「任务目录」替换 $OUT，查看最后记录的步骤
rea-video timing "$OUT"

# 两位组员用同一视频、同一模型和相同选项分析后，对比各步耗时
rea-video timing "A/timing.html" "B/timing.html"
```

并行步骤的时间会重叠，不能直接相加。命令之间的间隔可能包括智能体看图复核或等待用户操作。比较两台电脑时，先看是否一台首次下载模型、另一台用了缓存，再看模型请求和重试耗时。只有模型接口自身的 429 会计入模型限流，下载站错误另算。代理设置或超时不足以证明 VPN 慢。验证本地网络时只切换网络，验证 VPN 时只换线路，其他条件保持一致。

整机 CPU 使用率按采样区间计算，内存和输出盘记录采样时的可用空间。主程序读写量包含非磁盘请求，不能当成磁盘速度。CPU 区间平均占用达到 90% 或可用内存、磁盘少于 1 GiB 会提示核对，提示不改变分析行为。近期活跃任务只统计同一父目录下自动编号且最近约 30 秒仍有未结束记录的任务。强制中断可能短暂计入，其他目录、设备或账号用量不可见。

**组内排查只需分享 `timing.html`。** 计时数据保存在本机，包含 CPU、内存、是否配置代理、视频参数和部分视频内容的指纹，不记录画面、密钥、原始网址、完整路径或报错原文。请勿附上原片、整个输出目录、`.env` 或控制台记录。

## 和 capsule-cinema 一起复刻

`plan` 优先使用本次指定的复刻目标，其次用任务配置或 `prefs engine` 保存的目标。都没设置时只按 Seedance 2.5 格式编排提示词。分析和规划不会调用视频生成模型，方案中的调用次数是预计值。

用户明确要求实际生成时，先试运行并说明费用。确认后才执行下方注释中的生成命令，取得结果后再拼接。

```bash
CC=~/code/github/capsule-cinema   # capsule-cinema 仓库；也可以设 CAPSULE_CINEMA_ROOT，或 rea-video prefs capsule_root "$CC" 设一次，之后不用再带 --capsule-root
rea-video plan "$OUT"                                                           # 按目标格式出复刻方案并检查
rea-video remake-plan "$OUT/breakdown.json" --capsule-root "$CC"                  # 方案里的生成单元 → 生成任务和交接文件（检查有错误时不出）
rea-video remake-run "$OUT/remake/jobs.json" --capsule-root "$CC" --dry-run      # 预览任务
# rea-video remake-run "$OUT/remake/jobs.json" --capsule-root "$CC"              # 确认后再生成，会计费
# rea-video assemble "$OUT/breakdown.json" "$OUT/remake/results.json" --capsule-root "$CC"  # 转交 capsule-cinema 拼回并验收；加 --overlays 把字幕和花字叠回换掉的镜头
rea-video capsule-draft "$OUT/breakdown.json" --capsule-root "$CC" --capsule-name my_remake
```

- 静态图推拉和静帧：不调模型，本地用测得的缩放和平移参数精确重建。
- 代码渲染和录屏：报告给出文字轨和版式，用 Remotion 重建。
- 字幕、花字、贴纸：不进生成提示词。从原片取的参考（参考视频、关键帧、首尾帧）都擦掉了字；生成完用 `assemble --overlays` 叠回。
- `capsule-draft`：通过 capsule-cinema 自带的 `tool_factory` 注入拆解结果，生成可复用的配方草稿，不需要改 capsule-cinema 的代码。

见 [capsule-cinema.md](capsule-cinema.md)。

## 命令

| 命令 | 作用 |
|---|---|
| `decompose VIDEO [-o OUT_DIR \| --out-root PARENT] [--vlm] [--no-ocr] [--ocr-lang zh\|en\|ja\|ko] [--lang zh\|en] [--no-packaging] [--max-vlm-shots N] [--no-asr] [--asr-lang auto\|bn] [--no-speakers] [--no-moments]` | 拆解，输出 breakdown.json、report.html/md、拆片包（`VIDEO.md` + `video/`）、storyboard.jpg、每镜首尾帧，`packaging/`（字幕 SRT、带样式的 ASS、包装时间轴、贴纸截图），以及 `sfx/`（每处音效从原片剪出的一小段，报告音效表里可直接试听）；`--lang en` 让结论、报告、`summary` 输出和 VLM 描述都用英文（默认中文；agent 按用户提问的语言选，`rea-video prefs lang en` 可设成默认；breakdown.json 里的 `*_zh` 字段名保留，内容跟报告语言走）；`--no-packaging` 跳过包装层（省约每分钟 30–50 秒）；`--ocr-lang en` 用英文识别模型读纯英文字幕，词间空格更准（约 8 MB，不认中文，中英混排保持默认）；`--ocr-lang ja` 用日文识别模型读字幕和花字（首次使用自动下载约 10 MB 到 `$REA_VIDEO_MODELS`，离线时可用 `$REA_OCR_REC_MODEL` 指向本地模型），`rea-video prefs ocr_lang ja` 可设成默认；`--ocr-lang ko` 同理用韩文识别模型（PP-OCRv5，约 14 MB），并关掉文字方向分类（它会把韩文行误判成倒置、读成乱码）；`--max-vlm-shots N` 是最多发给 VLM 的调用数（默认 60），镜头更多时先看最拿不准的，其余只靠确定性取证，`VLM:` 一行会写明送了多少个；装了可选的 `rea-video[asr]` 时会在人声干声上做本地语音识别，带时间的台词写进 `speech.lines` 和报告的脚本表（机器听写，未校对），`--no-asr` 跳过；台词是孟加拉语时加 `--asr-lang bn`，换用孟加拉语识别模型（SenseVoice 不认孟加拉语，会听成英/日/韩文；首次使用自动下载约 90 MB 到 `$REA_VIDEO_MODELS`），`rea-video prefs asr_lang bn` 可设成默认 |
| `survey VIDEO [-o OUT_DIR \| --out-root PARENT] [--vlm] [--no-detail] [--workers N]` | 先看后拆：第一轮把全片排成一张小格总览图（只为找切点，格子小省 token；张数按剪辑快慢定，一半等距、一半放在画面变化多的地方），问每两格之间是同一画面、画面变化多、硬切、转场还是看不清；转场和看不清的地方下一轮放大逐帧再看（总览上已经够密的转场、相邻两帧之间的看不清不再放大，由画面变化曲线定）（转场按变化最大的帧抽，同一轮的任务可以并发，最多三轮）；切点定下来后每镜都上关键帧图（动作多的镜头出候选帧，短镜头几格），让 AI 挑出关键帧、标明是哪一种，并判断画面是怎么做出来的。每张图都填到模型不缩图的大小（约 1568 px / 1.15 MP），一张能放多少格就放多少。问答是 JEV 格式：`state` 放材料，问题带 `criteria`，答案只写选项和概率。结果写进 `survey/timeline.json`（切点、转场时长、每镜关键帧、镜头长度、画面变化曲线、每段底层画面判断），decompose 按它切镜，报告和拆片包的「节奏与关键帧」也来自它。没有 VLM 时由 agent 回答：命令输出要看的图和要写的答案文件，答完再跑同一条命令；`--vlm` 用配置的模型自动答；decompose 开了 VLM 时会自动先跑（`--no-survey` 跳过） |
| `stems VIDEO [-o OUT_DIR \| --out-root PARENT]` | 单独分离音轨，新任务默认创建独立目录 |
| `review OUT_DIR` | 给能看图的 agent 生成逐镜看图任务（review_tasks.json）和答案模板（review_answers.json） |
| `moments OUT_DIR [--vlm] [--no-vlm] [--redo]` | 找特殊时刻：魔术的变化瞬间、剧情反转、高潮、穿帮。先给台词、画面上的字、整片小格总览和工具候选（有人惊呼、人声突然变大、快速动作后定住，只作提醒），定出有特殊时刻的段落和类型；再把每段排成大格逐帧图，挑出初始状态、手法 / 关键动作、变化瞬间和反应；变化落在两格之间时再逐帧看一次；最后把每个时刻讲成 3-6 步（关键一步、变化的逐帧区间、确定时的红圈位置、放大区域、看得到的 / 推测的 / 为什么没发现）。总览按画面变化抽帧（动得多的地方密，几乎一样的帧合并）。结果进报告「特殊时刻」一节和 `video/moments.md`，每个时刻导出：编号图解加逐帧过程（`M1.jpg`）、揭秘时刻慢放（`M1_slow_*.mp4`：只放变化那一段，每帧停 0.2 秒、带时间，关键一帧画圈停住）、揭秘短片（`M1_reveal_*.mp4`：原速 → 变化慢放放大 → 定格 → 反应）、带声音的原片段和关键帧原图（`moments/`）。没有 VLM 时由 agent 回答，答完再跑同一条命令；VLM 能收视频时会连声音一起附上片段；只有 `GEMINI_API_KEY` 时走 Gemini 自己的接口。decompose 开了 VLM 时会自动做（约多 3–5 次调用，`--no-moments` 跳过） |
| `apply-review OUT_DIR [ANSWERS] [--by NAME] [--lang zh\|en]` | 把 agent 看图的答案和确定性结果融合，重写 breakdown.json 和报告；`--lang` 可以在这一步换报告语言（结论、证据和报告文字重新生成，VLM 已写好的描述和提示词保持原语言） |
| `correct OUT_DIR --shots N --label L [--real yes/no] [--note]` | 用户指出判错：改正结论和报告，并记入记忆（以后同一文件自动套用，同类镜头复核时提示） |
| `prefs [KEY VALUE] [--note TEXT]` | 用户偏好：默认引擎、是否默认开 VLM、VLM 配置文件、复核者名字、报告语言（`lang zh\|en`）、给 agent 的自由文字说明 |
| `memory [--export-labels YAML]` | 看记住了什么（偏好、常见纠正类型）；把纠正导出成评测样本 |
| `probe VIDEO` | 只看元数据线索（拍摄设备、AIGC 隐式标识、C2PA、编辑器签名） |
| `summary breakdown.json` | 紧凑打印结论，标出需要复核的低置信镜头 |
| `timing OUT_DIR` 或 `timing A/timing.html B/timing.html` | 查看最新计时日志，或对比多份耗时报告 |
| `videomd OUT_DIR` | 从 breakdown.json 重新生成拆片包（`VIDEO.md` + `video/`，给模型和下游程序读，格式见 [videomd.md](videomd.md)）；decompose 和 apply-review 会自动生成 |
| `videomd OUT_DIR --check` | 校验目录是否符合拆片包规范，不合格时逐条列出问题 |
| `pdf OUT_DIR` | 把 report.html 打印成 report.pdf（用本机的 Chrome / Chromium / Edge，`REA_CHROME` 可指定路径；正文的折叠内容展开，时间轴、逐镜取证这类查阅数据保持折叠） |
| `tiles VIDEO --start --end --every [--grid]` | 按时间抽帧拼图，近距离复核；`--grid` 每格画 0.1 一条的网格（整幅画面坐标），给特殊时刻的红圈定位用 |
| `frames OUT_DIR [--every 0.25] [--points 4000] [--all]` | 代码渲染镜头按场景切分（画上去的东西整体换了位置或形状就算新场景），写出 `frames/`：每场景首 / 中 / 尾原尺寸帧、`scene_XX_layer.png`（画上去那一层的抠图，背景和文字已去掉）、`points/scene_XX.json`（这一层的采样点）、`scenes.json`（底色、背景光、前景颜色、块数、范围、重心随时间的轨迹）；深底浅底都适用；decompose 遇到代码渲染镜头会自动跑 |
| `compare REF REMAKE [--scenes frames/scenes.json] [-o DIR]` | 逐帧比较复刻和原片画上去的那一层：落在哪、形状重合度、多少；两边各按自己的底色取前景，换了底色也能直接比；并给出要改什么（整体早晚几秒、偏左偏右、铺开范围、多少、前景颜色和底色差多少），整段、每个场景、最差的几帧各一份；`-o` 写出 `compare.json` 和最差时刻的左右对比图 `compare_worst.jpg` |
| `drive OUT_DIR [--shots 3-7] [--depth] [--no-clean] [--prefer 10] [--max 15]` | 舞蹈 / 动作镜头的驱动视频：擦掉后期字幕和贴纸，在动作停顿、靠近拍点处切段，写出 `drive/seg_XX.mp4`（无声）、`seg_XX_first.jpg`（角色图按它对齐景别和朝向）、`seg_XX_music.wav`、`segments.jpg` 和带各路线提示词的 `README.md`；默认用复刻方案里的「动作驱动」单元（看图复核时 `performance.move` 标出的镜头）；`--depth` 同时出深度视频（需要 transformers + torch） |
| `drive OUT_DIR --join [RESULTS]` | 把生成好的段（默认 `drive/results.json`：`{"seg_01": 路径}`）按段长对齐、拼起来、按镜头切开，写进 `remake/mine.json`，再跑 `remake` 出对比片 |
| `eval labels.yaml` | 在带标注的样本上评测准确率和切点 F1 |
| `capsule breakdown.json` | 导出 capsule-cinema 的视频分析 JSON |
| `models [ID]` | 列出能力地图里的生成模型；带 id 时打印这个模型的提示词写法和关键帧要求（`models keyframes` 是关键帧通用做法）；`~/.rea-video/capabilities/models/*.yaml` 里补充的模型也会列出 |
| `plan OUT_DIR [--model ID] [--generate ai\|all]` | 按复刻意图 `remake/intent.yaml`（模型、整条重做还是只做 AI 镜头、换什么）出报告第二部分：生成单元、每次喂什么、提示词草稿和方案检查；`remake/prompts.json` 里按模型写好的最终提示词会做格式检查；拆解结果不变 |
| `remake-plan` | 把方案里的生成单元写成任务和交接文件 |
| `remake` / `assemble` | 转交 capsule-cinema 拼回成片并验收 |
| `remake-run JOBS [--dry-run] [--only G2\|2,5\|shot_002] [--capsule-root]` | 转交 capsule-cinema 执行复刻任务（会计费）；有任务没生成出视频时退出码非 0 |
| `capsule-draft breakdown.json` | 生成 capsule-cinema 胶囊草稿 |

## 工作流（设计目标；目前完成到拆解和 AI 镜头复刻）

```
Ingest ─► Decompose ─► Video IR ─► Plan ─► Reconstruct ─► Verify ─► Remix
 导入      拆解/拉片     源码        路由     重建           差分验证   批量改写
```

| 阶段 | 状态 |
|---|---|
| Ingest、Decompose、Video IR（`breakdown.json`） | 已可用，即本仓库主体 |
| Plan | 已可用：每镜给出复刻路线；AI 类镜头生成 capsule-cinema 任务 |
| Reconstruct | 部分可用：AI 镜头交给 capsule-cinema，静态图推拉本地重建；代码层只给出文字轨和版式，还不生成 Remotion 工程 |
| Verify | 部分可用：`assemble` 拼回成片并输出对比视频；自动打分还没做 |
| Remix | 未开始 |

1. **Ingest（导入）**：probe、抽帧、分离音轨。
2. **Decompose（拆解）**：本地工具测量切镜、文字轨迹、分割、相机运动、节拍和字级对齐。当前智能体或用户启用的 VLM 依据实际收到的素材判断镜头意图、表演和风格。
3. **Video IR（源码）**：时间线 → 轨道 → 片段。每个片段标注渲染方式（`code` / `gen` / `footage` / `audio`），并附参数、证据和 unknowns。
4. **Plan（路由）**：读取 [能力地图](../rea_video/capabilities/README.md)，把每个生成单元路由到原语和模型，输出 Shot Recipe，包含成本预估和需要用户确认的节点。
5. **Reconstruct（重建）**：代码层用 Remotion 等渲染，生成层调用模型，音频层用 TTS、音乐、音效，最后合成。
6. **Verify（验证）**：检查切点对齐、OCR 文本一致性、布局 IoU、感知相似度、主体一致性、运动轨迹、节拍和口型，输出 scorecard，由 agent 循环修复得分最差的镜头。
7. **Remix（改写）**：换人、换货、换文案、换语言、换画幅时，只重新渲染受影响的层。

## 两种模式

- **fidelity（高保真复刻）**：目标是结构、节奏、运镜、文字和动效逐项对齐，用分数说话。
- **adapt（创意改编）**：保留原片"为什么有效"的关系，比如钩子、揭示、节奏，内容按新主题重写。

两种模式可以按层混用。例如节奏和运镜走 fidelity，人物和文案走 adapt。

`rea-video clean-paths <dir> [--apply]`：清掉旧拆解包里的本机路径，方便分享；默认只报告。生成任务等运行时还要用的路径会保留并列出。
