<!-- senlin-video 0.1.5 · 精简复刻流程，复用未变素材，默认只写中文提示词 -->
# senlin-video 命令行参考

日常使用可以直接把视频交给智能体，例如“帮我复刻这条视频，整片按 Seedance 2.5 编排提示词，保留人物动作、台词和运镜”。智能体按 [操作流程](../skills/rea-video/SKILL.md) 调用本机的 `rea-video`。项目名为 senlin-video，命令和技能目录沿用 `rea-video`。

新任务默认覆盖整片，包括真人实拍、录屏和静帧。多个镜头可以编在一个生成单元里。**分析使用当前智能体和用户配置的模型。Seedance 2.5 是提示词格式，整个流程不会自动提交视频生成任务。**

## 安装与自检

需要 Python 3.10 或以上版本，以及 FFmpeg 和 ffprobe。首次安装会下载依赖，首次处理声音或字幕时还可能下载模型。网络、权限或 Python 版本问题都可能导致安装失败。

已有仓库时直接进入该目录，跳过前两行。从仓库根目录运行以下命令，Windows 可使用 Git Bash。

```bash
git clone https://github.com/xiaokaikiss-cmd/senlin-video.git
cd senlin-video
bash scripts/install_skill.sh
rea-video --version
rea-video doctor --skill-dir "./skills/rea-video" --json
```

最后一条检查仓库副本。**排查某个窗口时，请换成该窗口实际读取的 SKILL.md 所在目录。** 只有 `rea-video doctor` 时可查看发现的副本，无法确认窗口加载的是哪份。更新插件或技能后重新打开窗口再查。程序与技能可能分别安装，发现多个副本时先核对，保留原有文件。

- `ready` 和 `issues` 分别说明基础功能是否就绪、还缺什么。自检不安装软件，也不下载模型。程序就绪时，字幕、语音识别或语音分段文件仍可能缺失。
- 如果命令不存在，先在仓库运行 `python -m rea_video.doctor` 检查源码环境。手动安装可在当前 Python 环境执行 `python -m pip install -e ".[ocr,asr]"`。可选依赖失败时先用 `python -m pip install -e .` 安装基础程序。
- [安装与故障处理](../skills/rea-video/references/setup.md) 提供 PowerShell、macOS、Linux 的安装、连接技能、更新及离线准备语音模型的步骤。安装完成后再用实际的 `rea-video` 命令检查。

## 快速开始

以下命令分步执行。看图、听音、写提示词等环节要由智能体完成。先运行 `rea-video memory` 查看已保存的偏好。需要查看某条命令的选项时使用 `rea-video 命令名 --help`。

### 1. 新建任务并预览

能看图的智能体先运行以下命令。

```bash
rea-video survey "ref.mp4" --no-vlm
```

首次运行 `survey`、`decompose` 或 `stems` 时省略 `-o`，默认新建 `out/日期_时间_视频名_随机编号/`。需要其他保存位置时用 `--out-root "目标父目录"`。保存本窗口返回的 `task_id`、`out` 和 `timing`。下文的 `$OUT` 用 **本任务的 out 完整路径** 替换，保留引号。后续命令使用同一目录，多个窗口各用各的。即使文件同名，也不要按修改时间猜目录。

当 `status` 为 `waiting`，按以下步骤处理这一轮。每轮在两条 `trace` 命令之间查看 `images`，按 `tasks` 把答案写入 `waiting` 指定的文件。重复至 `done`。

```bash
rea-video trace "$OUT" start survey
# 查看预览图，填写本轮答案
rea-video trace "$OUT" stop survey
rea-video survey "ref.mp4" --no-vlm -o "$OUT"
```

### 2. 拆分镜头和处理声音

```bash
rea-video decompose "ref.mp4" --no-vlm --lang zh -o "$OUT"
```

- 没有手工预览时，省略 `-o "$OUT"` 新建任务。上面的 `--no-vlm` 让本地程序不另调外接视觉模型，当前智能体仍可看图复核。
- 只有用户已明确启用并配置外接视觉模型时才用 `rea-video decompose "ref.mp4" --vlm --lang zh` 直接开始，程序会自动预览。需要指定配置文件时将 `--env-file "文件路径"` 放在子命令前。
- 只有当前会话能将本地音频直接传给用户配置的模型时才加 `--agent-audio`。已有有效整片听音结果会先复用。不支持或不确定时省略这个参数，默认走本地 SenseVoice。不能靠模型名或电脑能播放音频来判断。
- 从拆解到复核都静默处理，不启动播放器、不录制系统声音。分轨和音效链接只供用户手动试听。

若 `audio.status` 为 `waiting`，执行下面这一轮。音频和模板路径分别由 `audio.media`、`audio.answers` 给出，均相对本任务目录。

```bash
rea-video trace "$OUT" start audio
# 直接听完整段后填写模板。无法输入或请求失败时保留 heard=false，立即继续
rea-video trace "$OUT" stop audio
rea-video audio "$OUT"
```

保留模板里的 `id`。确实听到时填 `heard=true`，逐条填写 `lines` 的起止秒数 `start`、`end` 和台词 `text`。可按实际听到的内容补充说话人 `speaker` 和语气 `delivery`。确认没有对白时填 `no_speech=true` 和空数组。没有有效听音结果时，程序尝试本地转写。仅有字幕或转写时，语气仍待确认。

如果出现 `unavailable`，按提示补齐缺少的依赖、音频文件或模型，再执行 `rea-video audio "$OUT"` 即可补做语音，无需重新拆片。模型缓存默认位于 `~/.cache/rea-video/models`，可用 `REA_VIDEO_MODELS` 指定。

### 3. 逐镜复核

能看图时，结合 `storyboard.jpg`、声音时间线、`VIDEO.md` 和 `video/timeline.md`，按 [复核说明](../skills/rea-video/references/review.md) 核对人物、动作、镜位、光线、节奏、台词和转场。无法核实的内容保留说明。

```bash
rea-video review "$OUT"
rea-video trace "$OUT" start review
# 按 review_tasks.json 查看镜头图片，填写 review_answers.json
rea-video trace "$OUT" stop review
rea-video apply-review "$OUT" --by agent
rea-video summary "$OUT/breakdown.json"
```

### 4. 编排提示词并核对

本次指定的格式优先，其次是 `remake/intent.yaml` 保存的目标或 `prefs` 中的偏好，默认用 Seedance 2.5。旧任务如已保存其他复刻方式，会保留原设置。要明确改为整片 Seedance 2.5，首次编排时用 `rea-video plan "$OUT" --mode ai --model seedance-2.5`。换人换物时先按 [操作流程](../skills/rea-video/SKILL.md) 在原配置中补充替换内容与参考图。

```bash
rea-video trace "$OUT" start research
rea-video models seedance-2.5
# 核对目标格式、素材数量、时长和音频要求
rea-video trace "$OUT" stop research
rea-video plan "$OUT"
rea-video trace "$OUT" start prompts
# 依照草稿和参考素材，按单元编号写入 remake/prompts.json
rea-video trace "$OUT" stop prompts
rea-video plan "$OUT"
rea-video trace "$OUT" start verify
# 对照原片逐项核实覆盖范围、素材顺序、动作衔接、台词和检查结果
rea-video trace "$OUT" stop verify
```

第一遍 `plan` 生成草稿。智能体写入的终稿文件采用 `{"G1":"第一单元提示词","G2":"第二单元提示词"}` 这样的结构，编号以实际方案为准。第二遍 `plan` 读取终稿并检查。缺少的单元要说明，不能把草稿当成全部完成。只有用户明确要求外接模型改写时才用 `--rewrite-prompts`。

### 5. 同时交付分镜和耗时报告

成功或失败后，只要有任务目录，就运行以下命令。它汇总本任务已有的文件并结束网络采样，无需重新分析。

```bash
rea-video deliver "$OUT"
```

按实际返回路径交付 `report.html`（分镜与方案）、`storyboard.jpg`（分镜图）、`remake/prompts.json`（提示词）及 `timing.html`（耗时诊断）。说明任务编号、镜头覆盖范围、草稿或完成状态、总耗时和最慢的已测步骤。若智能体某阶段出错，例如在复核时失败，先运行 `rea-video trace "$OUT" stop review --failed`，再交付已保存的结果。即使分镜未生成，也要给出已有的耗时报告。

## 分析慢、卡住或报错时怎么查

双击本次任务的 `timing.html`。命令还没返回 JSON 时，先从本窗口终端的启动消息找到任务目录。日志写在该目录的 `timing/` 下。

```bash
rea-video timing "$OUT"
rea-video timing "A/timing.html" "B/timing.html"
```

| 想知道什么 | 看哪些记录 |
| --- | --- |
| 电脑处理慢在哪里 | 看本地步骤、CPU、可用内存与磁盘，再核对是否首次下载了模型。并行时间会重叠，“时间花在哪”只计一次。 |
| 智能体两次调用之间做了什么 | 成对的 `trace` 记录预览、听音、复核、查资料、写提示词和核对所占的时间。没有操作记录的时段会保留为未知。 |
| 模型是否限流、工具用了多久 | 本机直接发出的请求查看耗时、错误和重试。客户端内部细分需要它支持并单独启用 [Codex 或 OpenCode 记录](../scripts/agent-trace.md)。安装本项目不会自动修改客户端设置。 |
| 是本地网络、VPN 还是服务慢 | 默认约每 30 秒尝试检测默认网关、可用代理入口和本任务明确使用且能识别的服务入口。查看异常时间、连接波动与路由变化。采样不调用模型，也不上传视频。 |

例如，写提示词的阶段用了 10 分钟，若看不到模型请求记录，只能确认这 10 分钟在该阶段。若模型接口返回 HTTP 429，则有明确限流记录，但还需核对具体等待时间。OpenCode 的请求计时到收到响应头或报错为止，流式正文可能仍在返回。一次请求的等待时间也无法单独拆成传输、服务排队和模型计算。

网关可能不回包，本机代理可达也无法证明 VPN 出口正常。客户端未公开地址、没有对应配置、采样受限或长时间无活动时，部分网络数据可能缺失。对照测试可用同一视频和相同配置，先只换网络，再单独换 VPN 线路。设置环境变量 `SENLIN_NETWORK_WATCH=0` 可在启动前关闭采样。断电、强制关闭或目录无法写入时，记录可能不完整，程序无法从缺失的结束标记判断退出原因。

**组内排查只需分享本任务的 `timing.html`。** 其中可能包含设备、视频参数、视频指纹和耗时。不要发送原片、环境文件、对话、密钥或整个任务目录。

## 其他常用命令与选项

| 用途 | 示例 |
| --- | --- |
| 查看命令和偏好 | `rea-video --help`、`rea-video prefs`、`rea-video memory` |
| 识别字幕和对白 | 在 `decompose` 后加 `--ocr-lang en`、`ja` 或 `ko`，默认中英混排。孟加拉语对白用 `--asr-lang bn`。 |
| 按需关闭某项处理 | `--no-asr` 关闭本地转写，`--no-speakers` 跳过区分说话人，`--no-stems` 跳过音轨分离，`--no-ocr` 或 `--no-packaging` 跳过相应画面文字或包装分析。 |
| 单独分离声音 | `rea-video stems "ref.mp4"`，可在新任务目录的 `stems/` 查看音轨 |
| 放大一段动作 | `rea-video tiles "ref.mp4" --start 12.3 --end 13.1 --every 0.1 -o "$OUT/check.jpg"` |
| 导出分镜 PDF | `rea-video pdf "$OUT"`，需要本地 Chrome、Chromium 或 Edge |
| 供下游程序读取 | 查看 `breakdown.json` 和 [拆片包](videomd.md) 中的 `VIDEO.md`、`video/` |
