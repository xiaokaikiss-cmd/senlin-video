<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/logo-light.svg">
  <img src="docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Turn a reference video into a shot list and remake prompts.**

The default prompt format is **Seedance 2.5**. Planning never submits a video generation job.

Every breakdown is written in **[VIDEO.md](https://videomd.github.io/videomd/)**, an open format that agents read layer by layer.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](i18n/README_zh.md) | English | [Русский](i18n/README_ru.md) | [日本語](i18n/README_ja.md) | [한국어](i18n/README_ko.md) | [Español](i18n/README_es.md) | [Português](i18n/README_pt.md) | [Français](i18n/README_fr.md) | [Deutsch](i18n/README_de.md) | [Tiếng Việt](i18n/README_vi.md) | [বাংলা](i18n/README_bn.md) | [Türkçe](i18n/README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Help more people find senlin-video. Star this repo!*

<img src="docs/cases/demo.gif" width="440" alt="Product replacement in a reference clip">

Keep the camera movement and rhythm. Change the product.

</div>

## Quick start

Send the following to a command-capable agent such as Codex, OpenCode or Claude Code. Replace the example file path with your own.

```text
Install https://github.com/xiaokaikiss-cmd/senlin-video if needed. Prepare remake prompts for /path/to/video.mp4, keeping the action, camera movement and cuts. Include the shot report and timing report.
```

Each task gets its own folder. Open `report.html` for the shot list and prompts, and `timing.html` for the steps, elapsed time and any recorded errors. The agent can read `VIDEO.md`. If the agent’s own activity is unavailable, the report marks the gap as unobserved.

For a slow or failed job, open the timing report in that job’s folder. It contains a hardware summary and a partial video fingerprint. Share only that file with your team.

## Installation and checks

Run these commands from the repository directory with Python 3.10+, FFmpeg and Bash. On Windows you can use Git Bash.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

To update an existing Git checkout, run `git pull --ff-only` there and repeat the commands above. Restart the agent session. The check compares the selected skill with the program version and flags missing dependencies and duplicate copies.

[Manual installation and troubleshooting](skills/rea-video/references/setup.md)

Analysis can collect connection timings for the local gateway, proxy and configured service. See [optional Codex and OpenCode logging](scripts/agent-trace.md) for model requests and tool timings.

You can also use a plugin. The plugin ID, skill name and command remain `rea-video` for compatibility. The local program must also be installed.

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

## Examples

<p>
<a href="docs/cases/videos/dual_role.mp4"><img src="docs/cases/dual_role/thumb.jpg" alt="Mixed-media clip" width="18%"></a>
<a href="docs/cases/videos/salted_egg.mp4"><img src="docs/cases/salted_egg/thumb.jpg" alt="3D explainer" width="18%"></a>
<a href="docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="docs/cases/v10/thumb.jpg" alt="Product promo" width="18%"></a>
<a href="docs/cases/videos/qing_mv.mp4"><img src="docs/cases/qing_mv/thumb.jpg" alt="Music video" width="18%"></a>
<a href="docs/cases/videos/unboxing.mp4"><img src="docs/cases/unboxing/thumb.jpg" alt="Product unboxing" width="18%"></a>
</p>

## Remakes

These archived comparisons illustrate how to change the subject or setting. They were rendered separately.

Each GIF shows the original clip alongside OiiOii’s remake from its WeChat articles, a matching remake and a variation with a new subject, setting or props.

<table>
<tr><td>
<b>Overhead outfit change</b> · 12 s<br>
Same swap: woman → man, three outfits → matching menswear. Element swap: a girl in three historical Hanfu outfits in a Chinese study; the remote becomes a round fan.<br>
<img src="docs/cases/remake/outfit.gif"><br>
<a href="docs/cases/remake/outfit_compare.mp4">HD comparison video (with audio)</a> · <a href="docs/cases/remake/outfit_sheet.jpg">same-moment stills</a>
</td></tr>
<tr><td>
<b>Paper-craft / watercolor animation</b> · 30 s<br>
Same swap: new clay girl as the lead. Element swap: a fox; forest → coral reef, clouds → starry sky, sunset → aurora.<br>
<img src="docs/cases/remake/paper.gif"><br>
<a href="docs/cases/remake/paper_compare.mp4">HD comparison video (with audio)</a> · <a href="docs/cases/remake/paper_sheet.jpg">same-moment stills</a>
</td></tr>
<tr><td>
<b>Handheld product video</b> · 21 s · 11 shots<br>
Same swap: an original new product, English sticker → Chinese caption. Element swap: pink product, kitchen → camping table, new ingredients.<br>
<img src="docs/cases/remake/juicer.gif"><br>
<a href="docs/cases/remake/juicer_compare.mp4">HD comparison video (with audio)</a> · <a href="docs/cases/remake/juicer_sheet.jpg">same-moment stills</a>
</td></tr>
</table>

The HD comparison videos use the original audio. The originals and OiiOii versions come from the articles and are shown for comparison only.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## FAQ

<details>
<summary>Can I just repost someone else's video?</summary>

No. senlin-video is for learning a video's structure, pacing and techniques, then remaking it with material you have the rights to. Don't reuse other people's footage, music, characters or likeness. Follow platform rules and local AI-content labeling requirements when you publish.

</details>

## Docs

[VIDEO.md](docs/en/videomd.md) · [CLI](docs/en/cli.md)

Run `rea-video prefs lang en` for English reports, CLI help and messages.

## Community

Questions, breakdowns and remake ideas: [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Credits

Inspired by [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): work back from what you see to how it was made, back every claim with evidence, and verify by measuring.

Sound separation uses [UVR MDX-Net](https://github.com/TRvlvr/model_repo) for voice and music, and [BandIt v2](https://github.com/kwatcharasupat/bandit-v2) (Watcharasupat, Wu and Orife; weights CC BY-SA 4.0) for sound effects. Both models are downloaded on first use and are not part of this repo.

[Apache-2.0](LICENSE) · [NOTICE](NOTICE)
