<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**把参考视频拆成分镜，写出可用于复刻的提示词。**

默认使用 **Seedance 2.5** 提示词格式，整理方案时不会自动生成视频。

智能体可以通过 **[VIDEO.md](https://videomd.github.io/videomd/zh/)** 分层读取镜头和参考素材。

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | 中文 | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/zh/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *觉得有用就点个 Star 吧，能让更多人看到它！*

<img src="../docs/cases/demo.gif" width="440" alt="原片与换商品后的复刻效果">

保留原片的动作、运镜和节奏，替换商品。

</div>

## 快速开始

在 Codex、OpenCode 或 Claude Code 等能执行本地命令的智能体里发送下面这段话。把示例路径换成你的视频路径。

```text
请检查我有没有安装 https://github.com/xiaokaikiss-cmd/senlin-video ，缺少时再安装。帮我复刻 /path/to/video.mp4 ，保留原片动作、运镜和剪辑节奏，给我分镜、提示词和耗时报告。
```

每次任务都有独立目录。打开 `report.html` 查看分镜和复刻提示词，打开 `timing.html` 查看各环节用时和已记录的错误。`VIDEO.md` 供智能体按需读取。智能体未提供活动记录时，报告会标明哪些时间尚无法解释。

已安装的组员直接发视频，说「帮我按原片复刻，输出 Seedance 2.5 提示词」。也可以附上新商品图，说明要保留哪些动作、人物、构图和声音。

排查慢任务时，只需在组内分享 `timing.html`。它包含设备概况和部分视频的指纹。出现错误时，先查看已记录的步骤。

## 安装与自检

需要 Python 3.10 或更高版本、FFmpeg 和 Bash。Windows 可以用 Git Bash。在下载好的仓库目录运行以下命令。

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

已用 Git 安装的，在原仓库执行 `git pull --ff-only` 后再运行上面两条命令，重新打开智能体会话。自检会核对指定的技能文件和程序版本，提示缺少的依赖及可能重复的副本。

[手动安装与常见问题](../skills/rea-video/references/setup.md)

分析期间，程序会在条件允许时采样电脑到网关、代理及已配置服务的连接时间。需要进一步区分等待模型和执行工具的耗时，可查看 [Codex 和 OpenCode 的可选记录方式](../scripts/agent-trace.md)。

通过插件安装时，按使用的智能体选择一组命令。为了兼容旧安装，插件编号、技能名和命令继续使用 `rea-video`。插件和本地程序需要分别更新。

```bash
# Codex
codex plugin marketplace add xiaokaikiss-cmd/senlin-video
codex plugin add rea-video@senlin-video

# Claude Code
claude plugin marketplace add xiaokaikiss-cmd/senlin-video
claude plugin install rea-video@senlin-video

# Antigravity
npx skills add xiaokaikiss-cmd/senlin-video -g -a antigravity -y
```

## 案例

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="混合片" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D 科普片" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="产品宣传片" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="音乐 MV" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="开箱带货" width="18%"></a>
</p>

## 复刻效果

以下对比视频由其他工具提前制作，用来展示替换主体和场景的效果。

下方动图同步展示四个版本，包括原片、OiiOii 在公众号文章里展示的复刻、同款复刻和替换元素的版本。

<table>
<tr><td>
<b>俯拍换装</b> · 12 秒<br>
同款：女生换成男生，三套衣服换成对应男装。换元素：古风少女、三套汉服、中式书房，遥控器换成团扇。<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">高清对比视频（带声音）</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">同一时刻抽帧</a>
</td></tr>
<tr><td>
<b>纸艺 / 水彩动画</b> · 30 秒<br>
同款：主角换成黏土小女孩。换元素：主角换成小狐狸，森林换成海底，云端换成星空，晚霞换成极光。<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">高清对比视频（带声音）</a> · <a href="../docs/cases/remake/paper_sheet.jpg">同一时刻抽帧</a>
</td></tr>
<tr><td>
<b>手持商品展示</b> · 21 秒 · 11 镜<br>
同款：产品换成原创新款，英文贴字换成中文。换元素：樱花粉产品，厨房换成户外露营，食材换成草莓、燕麦奶、猕猴桃。<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">高清对比视频（带声音）</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">同一时刻抽帧</a>
</td></tr>
</table>

高清对比视频的声音用原片。原片和 OiiOii 版取自公众号文章，仅用于对比展示。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## 常见问题

<details>
<summary>可以拿别人的视频直接搬运吗？</summary>

不可以。senlin-video 用来学习视频的结构、节奏和做法，再用你有权使用的素材重新制作。请勿直接搬运他人的画面、音乐、角色或肖像。投放时请遵守平台规则和当地的 AI 生成内容标识要求。

</details>

## 文档

[VIDEO.md](../docs/videomd.md) · [CLI](../docs/cli.md)

## 社区

欢迎在 [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues) 提问，交流拆解案例和复刻思路。

## 致谢

思路来自 [REA（Reverse Engineer Anything）](https://github.com/morluto/rea)：从现象一路追到实现，结论都附证据，并且用测量来验证。

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
