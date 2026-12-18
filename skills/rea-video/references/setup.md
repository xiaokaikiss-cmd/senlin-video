<!-- Modified for senlin-video: local checks, installation and audio fallback. -->

# 本地检查与安装

## 先检查当前窗口

先说明首次安装可能因网络、权限或 Python 版本失败，失败时会给出手动安装步骤。使用用户当前的智能体和模型，内置 Seedance 2.5 提示词格式无需额外安装生成工具，也无需申请额外密钥。

```bash
rea-video doctor --skill-dir "<本次实际读取的 SKILL.md 所在目录>" --json
```

把占位符换成真实目录。没有实际路径时用 `rea-video doctor`，只报告发现了哪些副本，不能断言哪个已加载。若命令不存在或旧版还没有 doctor，在目标仓库目录使用 `python -m rea_video.doctor` 检查源码环境。仓库里的 Python 可能直接读到源码，仍需在安装完成后用本机命令核对。

- `ready` 为真，先看 `issues` 中的提醒。字幕识别、语音转写、拆片包校验缺失时，只说明需要补装的功能。不要为无关功能重复安装。
- `ready` 为假，按提示修复相应项目。只有基础依赖或明确指定的技能文件有问题时，才会返回退出码 1。
- 同一目录的多个链接只算一份。发现多个目录时，先核对所在窗口实际读到的技能版本。插件缓存也可能保留旧版本，不能仅凭数量认定冲突。检查结果只说明本机文件状态，无法读取智能体内存中的旧会话。
- 检查只在常见的用户、项目、插件目录查找本技能及名称含 Seedance 的可选技能。它不会执行其他技能，也不需要用户填配置。不要向对话粘贴密钥、环境变量或完整控制台日志。

## 分析模型

通常用当前窗口的模型看图。当前会话能直接传音频给该模型时由模型听音，否则默认用本地 SenseVoice 识别台词，不打开播放器。无需安装独立模型接口。只有用户明确启用外接分析才使用 --vlm。自定义接口需同时提供 REA_VLM_BASE_URL、REA_VLM_API_KEY 和 REA_VLM_MODEL。直接使用 Gemini 时需提供 REA_GEMINI_MODEL 和相应的密钥，只有密钥不会自动替用户选模型。明确指定 agy 或 Claude 客户端时沿用客户端选择，除非用户另外指定模型。配置缺失时用当前窗口继续能做的工作，不要自动换供应商。

## 首次安装或更新

在已经下载好的 senlin-video 仓库根目录执行。Windows 有 Git Bash 时也可以使用。

```bash
bash scripts/install_skill.sh
```

脚本先验证本地程序、技能版本和依赖，可复用时直接连接技能。首次安装默认尝试包含字幕识别和本地语音功能的程序，失败时会尝试基础安装。程序装好后自动核对版本和依赖。插件管理器提供的技能由插件管理器更新。旧的手动副本或不匹配的链接会保留并提示，先让用户核对，确认后再移到技能目录外备份并重新连接。

更新时先在原仓库确认没有未保存的改动，核对远端为 `https://github.com/xiaokaikiss-cmd/senlin-video.git`，再执行 `git pull --ff-only` 和上面的安装命令。插件或技能有变化时重新打开智能体窗口，使用实际读到的目录核对版本。

## 手动安装

已有仓库时直接进入该目录。还没下载时先执行以下两行。

```bash
git clone https://github.com/xiaokaikiss-cmd/senlin-video.git
cd senlin-video
```

### Windows PowerShell

已安装 Python 3.10 或以上版本、FFmpeg 的电脑跳过对应安装命令。新安装后重新打开 PowerShell 并回到仓库。用 `py -0p` 查看有哪些 Python，以下使用 3.12 举例。

```powershell
winget install Python.Python.3.12
winget install Gyan.FFmpeg
```

```powershell
py -3.12 -m pip install -e ".[ocr,asr]"
```

如果插件已提供技能，跳过创建链接。否则，根据当前智能体选择已有的技能父目录。Codex 通常用 `$HOME\.codex\skills`，OpenCode 通常用 `$HOME\.config\opencode\skills`。只在目标位置空缺时创建链接，命令不会覆盖旧文件夹。

```powershell
$skills = "$HOME\.codex\skills"
New-Item -ItemType Directory -Force -Path $skills | Out-Null
$dest = Join-Path $skills 'rea-video'
if (-not (Test-Path -LiteralPath $dest)) {
    New-Item -ItemType Junction -Path $dest -Target "$PWD\skills\rea-video"
}
rea-video doctor --skill-dir "$dest"
```

如果找不到命令，尝试 `py -3.12 -m rea_video doctor`。使用 `Get-Command rea-video -All` 在本机核对哪个程序排在前面。

### macOS 或 Linux

macOS 可用 `brew install python@3.12 ffmpeg`，Ubuntu 或 Debian 可用 `sudo apt install python3 python3-venv ffmpeg`。需要 Python 3.10 或以上版本。系统拒绝直接安装时使用独立环境。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[ocr,asr]"
.venv/bin/python -m rea_video doctor --skill-dir "$PWD/skills/rea-video"
```

后续使用 `.venv/bin/rea-video` 的绝对路径，或先执行 `source .venv/bin/activate`。没有插件时，将下列目录换为当前智能体的技能父目录。

```bash
skills="$HOME/.codex/skills"
mkdir -p "$skills"
dest="$skills/rea-video"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
    ln -s "$PWD/skills/rea-video" "$dest"
fi
.venv/bin/rea-video doctor --skill-dir "$dest"
```

## 提示某个客户端未更新

安装脚本会核对已有技能目录，保留个人文件。程序自检通过但仍有未同步的副本时，会列出路径并以未完成结束。已连到新版本的其他窗口可以正常使用。先核对当前窗口是否使用了列出的目录，确认个人改动已备份，再重新连接需要更新的副本。不要删除其他窗口的文件。内容相同的独立副本无需重装。

## 安装失败时

只给用户与本次报错相关的修复步骤。以下 `python` 指安装程序所用的解释器。如果使用 pipx，给同一隔离环境补包，例如 `pipx inject rea-video sherpa-onnx`。

| 看到的情况 | 处理方法 |
|---|---|
| 下载超时或连接中断 | 核对当前网络和代理能否访问依赖源，恢复后在原仓库重试。不要关闭证书校验。 |
| Python 太旧，或 onnxruntime 没有匹配的安装包 | 优先用 Python 3.12，Git Bash 可用 `PYTHON_BIN=python3.12 bash scripts/install_skill.sh`。 |
| 只有可选功能安装失败 | 在仓库使用 `python -m pip install -e .` 安装基础程序，再按需单独运行 `python -m pip install -e ".[ocr]"` 或 `python -m pip install "sherpa-onnx>=1.12"`。 |
| cv2 加载失败 | 在专用虚拟环境内运行 `python -m pip install --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"`。不要卸载其他项目共享的包。 |
| 版本不匹配 | 核对实际加载的技能文件夹和本地程序来源，更新同一个仓库的两部分，重开会话后执行自检。 |

## 音频和首次下载

优先根据当前会话是否能实际处理音频来选择路线。模型名称本身无法证明它收到了音频。当前会话处理不了音频或没有有效结果时，使用已装的本地语音识别。识别文本要结合字幕和实际声音核对，不能凭转写声称听到了语气。

`sherpa-onnx` 提供 SenseVoice 和说话人分离。SenseVoice 支持中、英、日、韩、粤语，首次转写下载约 160 MB 模型，说话人分离另需约 35 MB。孟加拉语使用 `--asr-lang bn` 选择独立模型。人声和配乐分离等其他本地功能也可能在首次运行时下载文件。缓存默认位于 `~/.cache/rea-video/models`，已有 `REA_VIDEO_MODELS` 设置时沿用。自检不下载模型，缺少模型且当前离线时告知用户哪些声音信息尚未确认。

## 安装成功但语音转写失败

自检分开显示语音识别程序、SenseVoice 和语音分段文件。首次使用会按需下载。缺少模型时，最简单的重试方法是在能连到下载站的网络下执行 `rea-video audio "任务目录"`。已经生成的分镜可以继续使用。

需要离线准备时，从本项目使用的 [上游语音资源](https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models) 获取下面两个文件，核对 SHA-256。Windows 用 `Get-FileHash -Algorithm SHA256 -LiteralPath "下载的文件"`，macOS 用 `shasum -a 256 "下载的文件"`，Linux 用 `sha256sum "下载的文件"`。

| 文件 | SHA-256 |
| --- | --- |
| silero_vad.onnx | 9e2449e1087496d8d4caba907f23e0bd3f78d91fa552479bb9c23ac09cbb1fd6 |
| sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17.tar.bz2 | 7d1efa2138a65b0b488df37f8b89e3d91a60676e416f515b952358d83dfd347e |

默认缓存目录是用户主目录下的 `.cache/rea-video/models`，若设置了 `REA_VIDEO_MODELS` 则用该位置。分段文件直接放在缓存目录里，识别模型解压时保留同名文件夹，确保其中有 `model.int8.onnx` 和 `tokens.txt`。只补缺失项，保留现有可用文件。执行 doctor 复查后用 audio 补做。
