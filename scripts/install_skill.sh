#!/usr/bin/env bash
# 把 rea-video skill 链接到常见 agent 的 skills 目录，并安装 CLI。可重复运行。
# PYTHON_BIN=python3.12 bash scripts/install_skill.sh   # 指定解释器
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
echo "安装前先检查现有环境。安装需要网络，若下载失败，将提示手动安装方法。"
echo "请保留原有技能文件夹。手动步骤见 skills/rea-video/references/setup.md。"

# ---- Windows (Git Bash / MSYS / Cygwin) ----
# pip 是 Windows 程序，读不懂 /c/Users/... 这种路径，要先转成 C:\Users\...；venv 的可执行文件在 Scripts/ 而不是 bin/；
# ln -s 默认会复制目录而不是建链接，skill 改用目录联接（junction）。
IS_WIN=0
case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) IS_WIN=1 ;; esac
PIP_ROOT="$ROOT"
VENV_BIN="bin"
if [ "$IS_WIN" -eq 1 ]; then
  PIP_ROOT="$(cygpath -w "$ROOT")"
  VENV_BIN="Scripts"
fi

# ---- ffmpeg ----
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "⚠ 没找到 ffmpeg / ffprobe，rea-video 跑不起来。安装：macOS 'brew install ffmpeg'，Ubuntu/Debian 'sudo apt install ffmpeg'，Windows 'winget install Gyan.FFmpeg'" >&2
fi

# ---- Python >= 3.10 ----
# 依赖 onnxruntime 只给已发布的 Python 版本出预编译包；太新的解释器（如刚发布的 3.15）装不上。
# 自动选择时优先 3.10–3.14，没有才退回更新的版本。
py_ok() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 10))' 2>/dev/null; }
py_known() { "$1" -c 'import sys; sys.exit(not ((3, 10) <= sys.version_info[:2] <= (3, 14)))' 2>/dev/null; }
CANDIDATES="python3 python3.14 python3.13 python3.12 python3.11 python3.10 python"  # Windows 上通常只有 python
PY="${PYTHON_BIN:-}"
if [ -z "$PY" ]; then
  for c in $CANDIDATES; do
    if command -v "$c" >/dev/null 2>&1 && py_known "$c"; then PY="$c"; break; fi
  done
fi
if [ -z "$PY" ]; then
  for c in $CANDIDATES; do
    if command -v "$c" >/dev/null 2>&1 && py_ok "$c"; then
      PY="$c"
      echo "⚠ 只找到 $("$c" --version 2>&1)，依赖 onnxruntime 可能还没有这个版本的安装包。装不上的话装一个 3.12，再 PYTHON_BIN=python3.12 bash $0" >&2
      break
    fi
  done
fi
if [ -z "$PY" ] || ! py_ok "$PY"; then
  echo "✗ 需要 Python ≥ 3.10（当前 ${PY:-python3}: $("${PY:-python3}" --version 2>&1 || echo 未安装)）。" >&2
  echo "  macOS: brew install python@3.12；Ubuntu: sudo apt install python3.12 python3.12-venv；Windows: winget install Python.Python.3.12；然后 PYTHON_BIN=python3.12 bash $0" >&2
  exit 1
fi
echo "使用 ${PY}（$("$PY" --version 2>&1)）"
install_failed() {
  echo "✗ 安装失败，见上面的输出。" >&2
  echo "可在仓库目录执行 $PY -m pip install .，再单独安装字幕和本地语音功能。" >&2
  echo "如果提示系统环境不允许安装，请按 setup.md 使用虚拟环境。" >&2
  if ! py_known "$PY"; then
    echo "  $("$PY" --version 2>&1) 太新，onnxruntime 等依赖可能还没有对应的安装包。换一个 3.10–3.14 的解释器：PYTHON_BIN=python3.12 bash $0" >&2
  else
    echo "  可以换个解释器重试：PYTHON_BIN=python3.12 bash $0" >&2
  fi
  exit 1
}

# 插件目录会随升级、卸载变动：从这里装时 CLI 不引用该目录，skill 也由插件自己提供。
EDITABLE="-e"
VENV="$ROOT/.venv"
PLUGIN_COPY=0
case "$ROOT" in
  */plugins/cache/*|*/plugins/marketplaces/*|*/.tmp/marketplaces/*)
    EDITABLE=""
    VENV="$HOME/.local/share/rea-video/venv"
    PLUGIN_COPY=1
    ;;
esac

# 由实际命令自检，避免从仓库直接 import 掩盖过旧的已安装程序。
SKILL_DIR="$PIP_ROOT/skills/rea-video"
reuse_install() {
  command -v rea-video >/dev/null 2>&1 || return 1
  rea-video doctor --skill-dir "$SKILL_DIR" --json 2>/dev/null | "$PY" -c '
import json, sys
try:
    d = json.load(sys.stdin)
except ValueError:
    raise SystemExit(1)
same = d.get("same_checkout") is True if sys.argv[1] == "0" else d.get("source") == "安装包"
ok = d.get("ready") and d.get("version") == d.get("installed_version")
raise SystemExit(0 if same and ok and set(d["libraries"].values()) == {"可用"} else 1)
' "$PLUGIN_COPY"
}

# ---- 安装 CLI：pip -> (系统 Python 不让装时) pipx -> 独立 venv ----
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
install_package() {
  if "$@" $EDITABLE "$PIP_ROOT[ocr,asr]" 2>&1 | tee "$log"; then
    return 0
  fi
  if grep -qi "externally-managed" "$log"; then return 1; fi
  echo "⚠ 完整安装失败。先尝试安装基础功能，已满足的依赖会继续使用。" >&2
  echo "以后可在仓库目录执行 $PY -m pip install '.[ocr]' 或 $PY -m pip install '.[asr]'。" >&2
  "$@" $EDITABLE "$PIP_ROOT"
}
if reuse_install; then
  echo "本地程序、技能版本及依赖已匹配，跳过重复安装。"
elif install_package "$PY" -m pip install; then
  echo "已安装本地程序。"
elif grep -qi "externally-managed" "$log"; then
  echo "系统 Python 不允许直接 pip 安装（PEP 668），改用隔离环境。" >&2
  if command -v pipx >/dev/null 2>&1; then
    install_package pipx install --force --python "$PY" || install_failed
  else
    mkdir -p "$(dirname "$VENV")"
    if [ ! -f "$VENV/pyvenv.cfg" ]; then
      if [ -e "$VENV" ]; then echo "⚠ $VENV 已存在且不是虚拟环境，已保留。" >&2; exit 1; fi
      "$PY" -m venv "$VENV" || install_failed
    fi
    PY="$VENV/$VENV_BIN/python"
    install_package "$PY" -m pip install || install_failed
    mkdir -p "$HOME/.local/bin"
    if [ ! -e "$HOME/.local/bin/rea-video" ] && [ ! -L "$HOME/.local/bin/rea-video" ]; then
      ln -s "$VENV/$VENV_BIN/rea-video" "$HOME/.local/bin/rea-video"
    fi
    echo "已装到 $VENV"
    case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "⚠ ~/.local/bin 不在 PATH 里，把它加进 shell 配置。" >&2 ;; esac
  fi
else
  install_failed
fi

verify_cli() {
  hash -r
  if command -v rea-video >/dev/null 2>&1; then
    rea-video doctor --skill-dir "$SKILL_DIR" && return 0
    echo "⚠ 本地命令没有通过自检，请检查是否有旧版本优先加载。" >&2
  else
    echo "⚠ 找不到 rea-video 命令，请检查 PATH，先用当前 Python 检查。" >&2
    "$PY" -m rea_video.doctor --skill-dir "$SKILL_DIR" || true
    echo "源码可运行也不能证明本地命令已安装。请检查 PATH 后重新验证。" >&2
  fi
  echo "请阅读 skills/rea-video/references/setup.md，修复后再次执行 rea-video doctor。" >&2
  return 1
}

if [ "$PLUGIN_COPY" -eq 1 ]; then
  verify_cli
  exit 0
fi

# ---- 链接 skill：只链到已经装了的 agent（都没装就链到 ~/.claude/skills） ----
# Preserve user copies and distinguish genuinely current ones from a stale
# client. Checking only SKILL_DIR would verify the checkout, not these files.
same_skill_files() {
  "$PY" -c '
from pathlib import Path
import sys
try:
    source, dest = map(Path, sys.argv[1:])
    required = [Path("SKILL.md")] + [p.relative_to(source) for p in (source / "references").glob("*.md")]
    matches = all((dest / p).is_file() and (source / p).read_text(encoding="utf-8-sig") ==
                  (dest / p).read_text(encoding="utf-8-sig") for p in required)
except (OSError, UnicodeError):
    matches = False
sys.exit(0 if matches else 1)
' "$SKILL_DIR" "$1"
}
targets=()
unverified=0
for home in "$HOME/.claude" "${CODEX_HOME:-$HOME/.codex}" "$HOME/.agents" "$HOME/.gemini" \
            "$HOME/.opencode" "${OPENCODE_CONFIG_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/opencode}"; do
  [ -d "$home" ] && targets+=("$home/skills")
done
[ ${#targets[@]} -eq 0 ] && targets=("$HOME/.claude/skills")
for dir in "${targets[@]}"; do
  mkdir -p "$dir"
  dest="$dir/rea-video"
  if [ "$dest/SKILL.md" -ef "$ROOT/skills/rea-video/SKILL.md" ]; then
    echo "已连接 $dest"
    continue
  fi
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if same_skill_files "$dest"; then
      echo "已保留内容一致的独立副本 $dest。下次更新时请重新核对。"
    else
      echo "⚠ 未更新 $dest。已有文件与当前版本不同或无法读取，原文件已保留。请核对个人改动，备份到技能目录之外后再重新链接。" >&2
      unverified=$((unverified + 1))
    fi
    continue
  fi
  if [ "$IS_WIN" -eq 1 ]; then
    cmd //c mklink //J "$(cygpath -w "$dest")" "$(cygpath -w "$ROOT/skills/rea-video")" >/dev/null
  else
    ln -s "$ROOT/skills/rea-video" "$dest"
  fi
  if [ "$dest/SKILL.md" -ef "$ROOT/skills/rea-video/SKILL.md" ]; then
    echo "linked $dest"
  else
    echo "⚠ 无法确认链接 $dest，请检查权限。" >&2
    unverified=$((unverified + 1))
  fi
done
verify_cli
if [ "$unverified" -gt 0 ]; then
  echo "⚠ 本地程序已通过检查，有 $unverified 处技能未确认更新。请在对应客户端核对实际加载目录。" >&2
  exit 1
fi
