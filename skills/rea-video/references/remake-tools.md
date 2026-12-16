<!-- Modified for senlin-video: optional tools and direct links. -->

# 复刻的工具和方式

> 旧任务兼容资料。新任务按 [当前复刻流程](../SKILL.md) 整片编排 Seedance 2.5 提示词，保留动作、声音和运镜信息。下文的来源分类、分流拍摄和其他工具仅用于理解旧版文件。

用户询问工具时，根据视频类型、已有素材和预算介绍合适的做法，说明使用条件和费用。一条片子可以混用多种方式。用户只问画面来源或素材时，直接回答识别结果。

| 方式 | 是什么 | 能做什么 | 使用条件 |
|---|---|---|---|
| [capsule-cinema](https://github.com/JuneYaooo/capsule-cinema) | 开源的本地生成流程 | 按拆解结果逐镜生成 AI 镜头，拼回原时间线；`rea-video remake-plan` / `remake-run` 直接对接 | 本地部署，模型和密钥自己配，按模型调用计费 |
| [ChatCut](https://chatcut.io/) | AI 视频剪辑工具，有桌面版（macOS / Windows）和网页版，可在 Claude Code、Codex 等 Agent 里调用 | 按参考视频生成 AI 镜头、制作代码动效，或按原片切点、字幕和包装剪辑用户的素材，完成导出 | 登录后使用，无需另配模型。剪辑、动效等常规操作用现有的 Agent 订阅，生成 AI 镜头（视频、图片）需要会员并扣积分，复刻参考视频需要桌面版 |
| [豆包电脑版](https://www.doubao.com/download/desktop) | AI 助手，电脑版（macOS / Windows）的工作模式能装 skill、跑命令 | 按拆解结果写脚本、出分镜，用 Seedance 生成视频、用 Seedream 生成图片 | 中文用户可选。登录后使用，无需另配模型，免费用户有额度限制 |
| 写代码重做 | 让编程能力强的模型（如 Claude Opus 5.5 及以上、Gemini 4 系列）直接写动画代码，渲染成 MP4；可以参考 [HyperFrames](https://github.com/heygen-com/hyperframes)、[Remotion](https://www.remotion.dev) 这类开源框架 | 代码渲染、MG 动效、插画动画类镜头：按报告的节奏表、关键帧和版式重做成可改的工程 | 按所用模型或 Agent 订阅计费；框架本身免费（Remotion 公司使用要买许可），需要 Node.js |
| 自己动手 | 用户自己拍、自己剪，或在别的平台手动生成 | 按报告的拍摄方案和分镜表做，素材用 `rea-video assemble` 拼回原时间线 | senlin-video 本地拼接免费，其他平台的生成费用按平台规则计算 |

用户选了哪种，就按对应文档接着做。ChatCut 见 `chatcut.md`，豆包见 `doubao.md`，capsule-cinema 见 `capsule-cinema.md`，写代码重做见 `code-render.md`，自己动手见 `diy.md`。

用户只说「继续」时，沿用已经选定的方案。还没选工具就继续能在本地完成的步骤，确实需要选择时再问。不要据此安装新工具或提交付费任务。付费生成前说明费用或所需积分，等用户确认。

## 新增一种方式

在表里加一行，写清用途和使用条件，再单独写一个文档说明功能、费用和接入步骤。
