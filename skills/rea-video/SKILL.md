---
name: rea-video
description: senlin-video 视频复刻。用户提供参考视频，想做同款、还原分镜、复刻部分镜头、换人、换商品或提取 Seedance 2.5 复刻提示词时使用。提取动作、运镜、台词和参考素材，输出分镜、复刻提示词及耗时报告。Use for video remakes, subject or product replacement and shot-by-shot prompts.
---

<!-- senlin-video version: 0.1.5 -->

# senlin-video 视频复刻

用户问怎么用时，介绍原样复刻、替换人物或商品、复刻指定镜头。直接接收视频或路径。用用户的语言回复。输出提示词和素材，不自动提交视频生成任务。保持当前智能体和用户的分析模型，默认按 Seedance 2.5 编排提示词。首帧、逐镜视频、纯动态和最终提示词只写中文，表演细节也无需另写译文。原片台词、画面文字、专名和参考标签保持原样。格式与分析模型分开。

## 运行前

先执行 `rea-video doctor --skill-dir "本次实际读取的技能文件夹"`。传这份 SKILL.md 所在目录。当前软件不提供目录时用 `rea-video doctor`，不能据此声称核实了本窗口的副本。若命令缺失、版本不一致或安装有问题，按 [安装与检查](references/setup.md) 核对。不要无故重装、删除其他副本，或读取用户的密钥。

首次安装前告诉用户需要 Python、FFmpeg 以及相关依赖，首次语音模型下载可能受网络影响。安装失败时，说明缺了什么、对复刻有何影响、贴出适合其系统的手动安装和验证命令。只缺可选项时继续可做的工作。新任务会在本机记录各阶段用时并轻量采样网络，说明见下文。

## 拆解和听音

全程静默处理音频，包括逐镜复核、分轨和 `stems/clips` 音效。禁止启动 ffplay、系统播放器或网页播放，也不要录制电脑声音转给模型。可以用 FFmpeg 静默提取音轨。报告里的试听链接仅供用户手动点击，智能体不打开，也不等用户试听。

先看 `rea-video memory` 中已保存的用户偏好。每个新任务首次调用省略 `-o`，用户指定父目录时用 `--out-root`。保存本窗口返回的 `task_id`、`out` 和 `timing`，立刻告诉用户编号及日志路径。下文 `$OUT` 均指该任务的实际目录。每轮和所有协作窗口都用这个值继续当前任务，不按时间猜目录。

1. 能看图时先运行 `rea-video survey "参考视频" --no-vlm`。若返回 waiting，运行 `rea-video trace "$OUT" start survey`，按任务要求看 images 并写入 waiting 指定的答案，结束时 `rea-video trace "$OUT" stop survey`。再用 `rea-video survey "参考视频" --no-vlm -o "$OUT"`，逐轮完成至 done。按同一轮图片一起回答，放大图先写 scenes，关键帧仅调整需要修正的镜头。无法看图时跳过预览。
2. 运行 `rea-video decompose "参考视频" --no-vlm -o "$OUT" --lang zh`。未做预览时省略 `-o`。仅在用户明确启用且已配置外接视觉模型时，直接运行 decompose 并替换为 `--vlm`，不再手工预览。外语原片也用中文编写提示词，台词和画面文字保留原文。OCR 语言可选 en、ja、ko，孟加拉语录音可用 `--asr-lang bn`。
   - 执行前自动判断当前会话是否能把本地音频直接作为音频输入交给用户配置的模型。只有确认能直接听时才加 `--agent-audio`。不按模型名猜，能读文件或播放声音也不代表模型能听。能力不支持或不确定时，省略该参数，默认用本地 SenseVoice。除非用户明确要求，不加 `--no-asr`。已有有效整片台词时程序会优先复用。
3. 仅在 `audio.status=waiting` 时运行 `rea-video trace "$OUT" start audio`，把 `$OUT` 下的 `audio.media` 直接作为音频输入。
   - 听到后在 `audio.answers` 指定的模板中保留 id，填 heard=true 及 lines（每项有实际起止秒 start、end，台词 text，可选 speaker、delivery）。只有确实听到才写语气。听完整段并确认没有对白时才填 no_speech=true 和空 lines。
   - 无法直接输入、请求失败或听不完整时，保留原模板 `heard=false`，立即进入下一步，不尝试播放或换模型。
   - 无论成功或失败，都执行 `rea-video trace "$OUT" stop audio`，紧接着执行 `rea-video audio "$OUT"` 合入台词或自动回退本地识别。若 unavailable，按返回提示补依赖再单独补做 audio，无需重新拆片。

## 逐镜复核

看 `storyboard.jpg`、已有的声音时间线、`VIDEO.md` 和 `video/timeline.md`。按需读 `video/shots/` 和 `video/*.md`。能看图时执行以下步骤，包括用户明确启用外接模型的情况。

```bash
rea-video review "$OUT"
rea-video trace "$OUT" start review
```

按 `review_tasks.json` 逐镜看 shots 下的联系表，补写 `review_answers.json`，要求见 [复核说明](references/review.md)。同一角色跨镜头保持身份与参考图一致。核对画面主体、动作、表演、服装、场景、镜位、光线、色彩、镜头运动、节奏转场、文字贴纸、参考素材和声音。保留原有表演和动作信息。需要细查时用 `rea-video tiles "参考视频" --start 12.3 --end 13.1 --every 0.1 -o "$OUT/check.jpg"`。无法看图时用已有结果并指明未能核实的画面。

```bash
rea-video trace "$OUT" stop review
rea-video apply-review "$OUT" --by "agent"
rea-video summary "$OUT/breakdown.json"
```

## 编排复刻提示词

1. 优先本次指定格式，其次用户明确保存的任务配置或偏好，否则用 Seedance 2.5 格式。默认整片编排，真人镜头也给出提示词。指定片段时只交付指定范围的分镜及对应提示词。要换人换物时把替换内容和参考图写到 `$OUT/remake/intent.yaml`，如已有意图则保留原有选项。示例：

   ```yaml
   mode: ai
   swaps:
     - from: 女主播
       to: 三十岁左右的男主播，短发，深色西装
     - from: 原片的口红
       to: 用户的保温杯
       image: /绝对路径/product.jpg
   adapt:                 # 换了主体就要写：原片动作对新主体不成立的，按新主体改写；逐条核对过都成立就写 adapt: []
     - at: 7.5            # 原片秒数；不写 = 整段
       source: 双手抓住前襟向两侧拉开
       why: 原片是没有拉链的开襟马甲；新棉服拉链拉到胸口
       now: 双手捏住拉链两侧的前襟轻轻往外展示面料，拉链始终拉着，衣服不打开
   ```

   **换主体不是照搬动作。**逐镜看原片里人碰到被换主体的动作，问新主体：有没有这个部件（没口袋不能插兜）、当前状态允不允许（拉好拉链的衣服扒不开）、重量材质对不对（厚羽绒转身不会飘）。不成立的写进 `adapt`：首选保留手臂动作、改成新主体能做到的效果；也可以先在画面里完成状态变化，或去掉这个动作。生成后在这些秒数抽帧核对。
2. 运行 `rea-video trace "$OUT" start research`，用 `rea-video models <id>` 查目标格式、核实日期及最新官方资料，核对单次时长、数量、参考帧、音频和提示词格式。无法联网时标明实际采用的资料。完成后运行 `rea-video trace "$OUT" stop research`。
3. 执行 `rea-video plan "$OUT"` 出复刻草稿。保留按时长、参考数量、原片动作、运镜和转场编排的原有生成单元。按图像编号及单元范围对应参考素材。
4. 沿用原有目标模型提示词写法。查阅同类镜头写法、模型资料与示例前先执行 `rea-video trace "$OUT" start research`，查阅结束执行 `rea-video trace "$OUT" stop research`，结合 `rea-video models <id>` 或用户已安装的对应提示词技能。改写开始时执行 `rea-video trace "$OUT" start prompts`。按草稿中分镜、参考标签、首帧运动及台词音效的格式核对，按生成单元将最终提示词写入 `$OUT/remake/prompts.json`，例如 `{"G1":"..."}`。仅用户明确要求用已配置的外接模型改写时才用 `--rewrite-prompts`。
5. 运行 `rea-video trace "$OUT" stop prompts`，再次执行 `rea-video plan "$OUT"` 并核对检查结果。需要人工核对的时间用 `rea-video trace "$OUT" start verify` 和 `rea-video trace "$OUT" stop verify` 记录。解决能修正的问题并重新编排，保留原有复刻检查。草稿未完成时如实告知。

同一任务再次换人物、道具、服装或场景时，`from` 沿用原片里的名称，更新替换设置后先跑 `rea-video plan "$OUT"`。根据待核对的单元和镜号检查新素材、参考图编号与接触动作，只更新相关段落，保留其他终稿。旧稿自动备份在 `remake/prompt-history/`。若只换图且逐镜核实原文仍适用，将 `remake/prompt-review.json` 里对应单元的 `reviewed` 设为 `true`，保留原有编号和版本。再跑一次 plan 核对结果。已导出的旧任务需要重新导出。

首帧参考按出镜人物逐人核对。同框两人各用自己的图，只换一人时优先用指定给该人的新图，其他人沿用各自首次出镜的基准图。换衣服、道具或场景时保留人物身份。

## 交付与诊断

成功、失败或中断时只要有任务目录，执行 `rea-video deliver "$OUT"`。按 [交付模板](references/output-template.md) 同时给分镜与耗时报告。各阶段发生错误时用对应 `stop 阶段名 --failed` 收尾，计时异常不打断复刻。不要重复运行分析来找日志。

本机网络采样覆盖系统网关、可用代理入口及已明确使用的接口入口，环境变量 SENLIN_NETWORK_WATCH=0 可关闭。日志不上传。使用 `rea-video timing "$OUT"` 看问题，按实测区分本机步骤、智能体阶段、直接请求、重试和未知时间。服务端排队、模型本身和具体 VPN 节点无法仅靠一次请求分开。模型与工具细分需要客户端支持并另行接入，未经同意不改宿主配置。分享排查信息只给本任务 timing.html。
