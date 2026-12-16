# 查看智能体在两次视频命令之间做了什么

默认安装可以记录阶段起止时间。想查看当前窗口中模型请求和工具执行的明细，可按使用的客户端单独接入。安装视频技能不会更改 Codex 或 OpenCode 的配置。

## 默认阶段记录

智能体在每一轮开始和结束时使用同一任务目录。以下示例中的 `$OUT` 指本窗口视频命令返回的完整任务目录。

```bash
rea-video trace "$OUT" start review
# 查看镜头图片，写好复核答案
rea-video trace "$OUT" stop review
```

| 阶段参数 | 记录的工作 |
| --- | --- |
| `survey` | 对照预览图划分镜头 |
| `audio` | 智能体听音、填写台词和语气 |
| `review` | 看图复核 |
| `research` | 查阅资料 |
| `prompts` | 编写提示词 |
| `verify` | 核对复刻方案 |

某阶段失败时，用 `stop review --failed` 等命令结束对应阶段。多轮工作每轮各记一次。计时命令写入困难时照常完成复刻。未配对的起止记录不会当成已完成的操作。

## 长时间运行

网络采样在后台约每 30 秒执行一次。普通步骤连续 10 分钟没有程序活动，或已开始的智能体阶段连续 30 分钟没有新记录，采样会自动停止，视频分析继续。后续本地分析命令可重新开始采样。交付或报错时收尾。报告标明超过 90 秒的采样空白，这段时间的网络状态未知。没有样本时，先检查系统是否允许后台进程和网络探测。可用 SENLIN_NETWORK_WATCH=0 关闭网络采样。

## 选装客户端记录

仅在你同意后，为需要排查的项目接入。先核对本机客户端支持下述事件。启用会给客户端增加少量记录开销，尤其 Codex 每次执行钩子时会启动一个本地 Python 进程。无需配置新模型或密钥。

请使用自动分配的每任务独立目录。默认任务父目录为项目下的 `out`。若指定了其他位置，启动客户端时把环境变量 `SENLIN_TRACE_ROOT` 设为实际父目录的绝对路径。为准确配对，让智能体直接执行上面的开始命令并保留终端返回的 `senlin-phase` 行。此行仅用于本轮本窗口的配对，不用发给组员。每个窗口一次只跟踪一个阶段。

### Codex

1. 用已安装本项目的 Python 执行 `python -I -c "import rea_video.agent_events"`，确认能在隔离模式中加载。若失败，请指定已安装本项目的虚拟环境解释器。下面的 `python` 应换成该解释器，最好使用可信绝对路径。
2. 在可信项目的 `.codex/hooks.json` 中合并以下内容，保留已有设置。四个事件各注册一次，按顺序同步处理。
3. 按 [Codex 的事件和审核说明](https://developers.openai.com/codex/hooks/) 查看命令并确认信任。命令行可打开 `/hooks`，桌面应用可在设置里的 Hooks 审核。

```json
{
  "hooks": {
    "PreModelRequest": [{"hooks": [{"type": "command", "command": "python -I -m rea_video.agent_events codex"}]}],
    "PostModelRequest": [{"hooks": [{"type": "command", "command": "python -I -m rea_video.agent_events codex"}]}],
    "PreToolUse": [{"hooks": [{"type": "command", "command": "python -I -m rea_video.agent_events codex"}]}],
    "PostToolUse": [{"hooks": [{"type": "command", "command": "python -I -m rea_video.agent_events codex"}]}]
  }
}
```

只记录当前会话、当前轮次中配对的请求尝试和工具调用，包括客户端发出的多次尝试。单独的失败和随后另一次请求不能确认中间都是重试等待。客户端未明确提供的状态码不会从错误原文猜测。某些工具只有返回事件，没有具体退出状态。结束表示客户端收到了工具返回，业务是否成功还要看视频程序记录。

### OpenCode V2

在需要排查的项目中创建独立的 `.opencode/plugins/senlin-video-timing/` 文件夹。将本仓库的 `scripts/senlin-opencode.mjs` 复制进去并命名为 `index.js`，再重新加载客户端。若该位置已有文件，请先检查已有配置以免覆盖。参见 [OpenCode 的本地插件加载方式](https://opencode.ai/docs/build/plugins/)及[服务端事件](https://opencode.ai/docs/build/plugins/server/)。

记录同一会话的工具调用、主会话原生 HTTP 请求到收到响应头或报错的时间，以及已明确决定重试后到下一次请求之间的间隔。后者可能包含其他客户端操作。流式正文接收和通过 WebSocket 发出的请求不在 HTTP 记录内。插件不改变模型设置和重试行为。

## 验证与停用

用新窗口跑一段短视频。智能体执行 `start review` 后，在同一轮里查看一张镜头图，再执行 `stop review`、并入复核、生成复刻方案。打开任务的 `timing.html`，查看「智能体记录」。如果只显示阶段，检查客户端版本、已启用的事件、输出父目录和开始命令的回执。阶段时间可能包含其他操作，不能据此认定模型或 VPN 慢。

配对只使用当前任务的随机回执和当前客户端事件，不翻阅历史对话。时间记录保存在任务的 `timing/agent/` 下。Codex 还在任务父目录临时保存以会话和轮次摘要命名的配对文件，正常结束阶段时清理。记录不会保存画面、提示词、会话原文、参数、工具结果、网址或密钥。可在 Codex 关闭这四个钩子，或停用本项目的 OpenCode 插件再重启客户端，阶段计时可继续使用。
