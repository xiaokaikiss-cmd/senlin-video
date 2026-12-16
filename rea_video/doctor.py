"""Local preflight. Keep the entry point usable even if pip failed halfway through."""
from __future__ import annotations

import argparse
import contextlib
import importlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path

from . import __version__

_VERSION = re.compile(r"<!--\s*senlin-video version:\s*(\d+\.\d+\.\d+)\s*-->")
_SKILL_NAMES = ("rea-video", "senlin-video")
_ROOT = Path(__file__).resolve().parents[1]
_SKILL = _ROOT / "skills/rea-video/SKILL.md"


def _skill_roots():
    """Search known skill locations only, never recurse into projects, chat logs or settings."""
    home = Path.home()
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    opencode = Path(os.environ.get("OPENCODE_CONFIG_DIR") or config / "opencode")
    for base, label in ((Path.cwd(), "项目"), (home, "用户")):
        for folder in (".agents", ".codex", ".claude", ".gemini", ".opencode"):
            yield f"{label} {folder}", base / folder / "skills"
    yield "Codex", codex / "skills"
    yield "OpenCode", opencode / "skills"
    for base in (codex, home / ".claude"):
        yield from (("插件缓存", p) for p in (base / "plugins/cache").glob("*/*/*/skills"))


def _read_version(file: Path) -> str:
    try:
        content = file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        return "不可读"
    if not re.search(r"(?m)^name:\s*['\"]?(?:rea|senlin)-video['\"]?\s*$", content):
        return "未识别"
    match = _VERSION.search(content)
    return match[1] if match else "无版本标记"


def _skills(selected: Path | None):
    # Canonical paths are local deduplication keys only. Never return names of personal directories.
    found, seedance, visited = {}, set(), set()
    unreadable = False

    def add(file, label):
        real = file.resolve()
        if real not in found:
            found[real] = {"sources": [], "version": _read_version(real), "selected": False}
        item = found[real]
        item["sources"].append(label)
        if label == "本次指定":
            item["selected"] = True

    try:
        if selected:
            add(selected.expanduser() / "SKILL.md", "本次指定")
        for label, root in _skill_roots():
            try:
                if root in visited or not root.is_dir():
                    continue
                visited.add(root)
                for candidate in root.iterdir():
                    name = candidate.name.lower()
                    if name in _SKILL_NAMES:
                        add(candidate / "SKILL.md", label)
                    elif "seedance" in name and (candidate / "SKILL.md").is_file():
                        seedance.add(candidate.resolve())
            except (OSError, RuntimeError):
                unreadable = True
    except (OSError, RuntimeError):
        unreadable = True
    return list(found.values()), len(seedance), unreadable


def _package(name: str) -> str | None:
    try:
        value = metadata.version(name)
    except (ValueError, OSError, metadata.PackageNotFoundError):
        return None
    # Report only the release number, dropping local build descriptions.
    m = re.match(r"\d+(?:\.\d+)*", value or "")
    return m[0] if m else None


def _library(module: str, package: str, minimum: tuple, max_major=None):
    # Presence alone misses broken native libraries and missing transitive dependencies.
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            lib = importlib.import_module(module)
        version = _package(package)
        if not version:
            m = re.match(r"\d+(?:\.\d+)*", str(getattr(lib, "__version__", "")))
            version = m[0] if m else None
        if not version:
            return "版本未知"
        parts = tuple(map(int, version.split(".")))
        if parts + (0,) * len(minimum) < minimum or (max_major and parts[0] >= max_major):
            return "版本不兼容"
        return "可用"
    except ModuleNotFoundError as exc:
        return "未安装" if exc.name == module.split(".")[0] else "加载失败"
    except Exception:
        return "加载失败"


def _libraries():
    # Mirror the package bounds in pyproject.toml. Either OCR backend works at runtime.
    ocr = _library("rapidocr_onnxruntime", "rapidocr-onnxruntime", (1, 3), 2)
    if ocr != "可用":
        other = _library("rapidocr", "rapidocr", (3, 4), 4)
        if other != "未安装":
            ocr = other
    return {
        "numpy": _library("numpy", "numpy", (1, 24), 3),
        "opencv-python-headless": _library("cv2", "opencv-python-headless", (4, 8), 5),
        "Pillow": _library("PIL.Image", "Pillow", (9, 0)),
        "PyYAML": _library("yaml", "PyYAML", (6, 0)),
        "onnxruntime": _library("onnxruntime", "onnxruntime", (1, 16)),
        "videomd": _library("videomd", "videomd", (1, 2)),
        "ocr": ocr,
        "sherpa-onnx": _library("sherpa_onnx", "sherpa-onnx", (1, 12)),
    }


def _tool(name):
    exe = shutil.which(name)
    if not exe:
        return "未安装或命令不可见"
    try:
        probe = subprocess.run([exe, "-version"], stdin=subprocess.DEVNULL, capture_output=True)
    except OSError:
        return "启动失败"
    return "可用" if not probe.returncode and name.encode() in probe.stdout.lower() else "启动失败"


def _manual_tools():
    if sys.platform == "win32":
        return "在 PowerShell 执行 winget install Gyan.FFmpeg，然后重新打开智能体。"
    if sys.platform == "darwin":
        return "在终端执行 brew install ffmpeg。"
    return "Ubuntu / Debian 执行 sudo apt install ffmpeg，其他系统通过本机软件管理器安装 FFmpeg。"


def _launchers():
    # Multiple PATH entries can point to the same executable.
    paths = set()
    for folder in dict.fromkeys(os.get_exec_path()):
        try:
            if folder and (p := shutil.which("rea-video", path=folder)):
                paths.add(Path(p).resolve())
        except (OSError, RuntimeError):
            continue
    return paths


def _same_checkout(folder):
    if not folder or not _SKILL.is_file() or not (_ROOT / "pyproject.toml").is_file():
        return None
    try:
        return _SKILL.samefile(folder.expanduser() / "SKILL.md")
    except (OSError, RuntimeError):
        return None


def audio_cache():
    """Do not import numpy or trigger a download when checking a partial installation."""
    from .speech_files import MODEL_DIR, MODEL_FILES, VAD_NAME, VAD_SHA256
    from .util import sha256_file

    root = Path(os.getenv("REA_VIDEO_MODELS", str(Path.home() / ".cache/rea-video/models")))
    try:
        recognizer = all((root / MODEL_DIR / name).is_file() and (root / MODEL_DIR / name).stat().st_size
                         for name in MODEL_FILES)
        vad = root / VAD_NAME
        valid = vad.is_file() and sha256_file(vad) == VAD_SHA256
        return {"SenseVoice": "已缓存" if recognizer else "未就绪", "语音分段": "已校验" if valid else "未就绪"}
    except OSError:
        return {"语音缓存": "无法读取"}


def check(skill_dir: Path | None = None) -> dict:
    issues = []

    def issue(level, reason, action):
        issues.append({"level": level, "reason": reason, "action": action})

    if sys.version_info < (3, 10):
        issue("error", "当前 Python 版本低于 3.10。", "请使用 Python 3.10 或以上版本，推荐 3.12。")
    dist = _package("rea-video")
    launchers = _launchers()
    if not launchers:
        issue("warning", "找不到 rea-video 命令。", "用当前 Python 执行 python -m rea_video doctor，或将安装目录加入 PATH。")
    elif len(launchers) > 1:
        cmd = "Get-Command rea-video -All" if sys.platform == "win32" else "type -a rea-video"
        issue("warning", "找到多个本地程序。", f"在本机执行 {cmd}，确认排在第一位的程序来自期望的安装位置。")
    if dist and dist != __version__:
        issue("warning", "本次运行的程序和 Python 安装记录版本不同。", "在目标仓库更新安装，再离开仓库目录重新自检。")
    same_checkout = _same_checkout(skill_dir)
    if same_checkout is False:
        issue("warning", "指定的技能文件与程序源码来自不同目录。", "手动复制也会出现此提示，更新后请检查两份文件是否同步。")
    copies, seedance, unreadable = _skills(skill_dir)
    if unreadable:
        issue("warning", "部分技能目录无法检查。", "检查智能体的目录访问权限和链接是否失效。")
    if skill_dir and not any(c["selected"] for c in copies):
        issue("error", "无法读取这次指定的技能目录。", "传入实际读取的 SKILL.md 所在文件夹。")
    if not copies:
        issue("warning", "在常用目录未发现此技能。", "插件用户可指定实际技能目录，其他用户按安装指南连接技能。")
    elif len(copies) > 1:
        issue("warning", "发现多份技能文件，部分可能只是缓存。", "优先核对本次实际读取的那一份，保留其他副本。")
    for item in copies:
        if item["version"] != __version__:
            source = "、".join(item["sources"])
            issue("error" if item["selected"] else "warning",
                  f"{source} 的技能与程序版本无法对应（{item['version']}）。",
                  "从同一份 senlin-video 更新技能和程序，重新打开会话后再检查。")
    if not skill_dir and copies:
        issue("info", "已发现的文件可能未被当前窗口加载。", "用 --skill-dir 指定本次实际读取的技能文件夹进行核对。")
    tools = {tool: _tool(tool) for tool in ("ffmpeg", "ffprobe")}
    for name, status in tools.items():
        if status != "可用":
            issue("error", f"{name} {status}。", _manual_tools())
    libs = _libraries()
    cache = audio_cache()
    if libs.get("sherpa-onnx") == "可用":
        missing = [name for name, status in cache.items() if status in ("未就绪", "无法读取")]
        if missing:
            issue("info", "、".join(missing) + " 尚未就绪。",
                  "首次本地转写时需要联网获取模型。若下载失败，按安装说明补齐后用 rea-video audio 加本次任务目录补做。")
    install = "在目标仓库用当前 Python 执行 python -m pip install .，然后重新自检。"
    optional = {
        "sherpa-onnx": '本地语音识别和说话人分离需要它。执行 python -m pip install "sherpa-onnx>=1.12"。',
        "ocr": '字幕识别需要它。在仓库执行 python -m pip install ".[ocr]"。',
        "videomd": '校验拆片包需要它。执行 python -m pip install "videomd>=1.2"。',
    }
    for name, status in libs.items():
        if status != "可用":
            issue("warning" if name in optional else "error", f"{name} {status}。", optional.get(name, install))
    return {
        "ready": not any(i["level"] == "error" for i in issues),
        "version": __version__, "installed_version": dist, "same_checkout": same_checkout,
        "source": "源码" if _SKILL.is_file() and (_ROOT / "pyproject.toml").is_file() else "安装包",
        "python": ".".join(map(str, sys.version_info[:3])), "launchers": len(launchers),
        "skills": copies, "seedance_skills": seedance, "tools": tools, "libraries": libs, "audio_cache": cache,
        "issues": issues,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rea-video doctor", description="本机检查，不安装软件、不下载模型。")
    parser.add_argument("--skill-dir", type=Path, help="当前智能体实际读取的 SKILL.md 所在文件夹")
    parser.add_argument("--json", action="store_true", help="输出可供智能体读取的 JSON")
    args = parser.parse_args(argv)
    data = check(args.skill_dir)
    if args.json:
        print(json.dumps(data))
    else:
        print(f"senlin-video {__version__}（{data['source']}） · Python {data['python']}")
        for item in data["skills"]:
            print(f"技能 {item['version']} · {'、'.join(item['sources'])}")
        print(f"可选的 Seedance 技能候选 {data['seedance_skills']} 份，内置提示词格式可独立使用。")
        print("  ".join(f"{k} {v}" for k, v in data["tools"].items()))
        print("  ".join(f"{k} {v}" for k, v in data["libraries"].items()))
        print("  ".join(f"{k} {v}" for k, v in data["audio_cache"].items()))
        for item in data["issues"]:
            level = {"error": "需处理", "warning": "提醒", "info": "提示"}[item["level"]]
            print(f"[{level}] {item['reason']}{item['action']}")
        print("基础检查通过。模型文件按需获取。" if data["ready"] else "请按上面的建议处理后重新检查。")
    return 0 if data["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
