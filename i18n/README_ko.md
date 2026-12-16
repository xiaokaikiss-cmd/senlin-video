<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**참고 영상을 장면별로 나누고 재현에 필요한 프롬프트를 만듭니다.**

기본 프롬프트 형식은 **Seedance 2.5**입니다. 계획을 세울 때 영상 생성은 자동으로 실행되지 않습니다.

분석 결과는 **[VIDEO.md](https://videomd.github.io/videomd/)** 형식으로 출력됩니다. 에이전트가 단계별로 읽는 영상 분석용 오픈 포맷입니다.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | 한국어 | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *더 많은 사람이 senlin-video를 찾을 수 있게 Star 한 번 눌러 주세요!*

<img src="../docs/cases/demo.gif" width="440" alt="카메라 움직임과 리듬은 유지하고 상품만 바꾼 예시입니다.">

카메라 움직임과 리듬은 유지하고 상품만 바꾼 예시입니다.

</div>

## 빠른 시작

OpenCode, Claude Code, Codex처럼 명령을 실행할 수 있는 에이전트에게 다음과 같이 요청하세요. 예시 경로를 실제 동영상 경로로 바꾸세요.

```text
필요하면 https://github.com/xiaokaikiss-cmd/senlin-video 를 설치하고 /path/to/video.mp4 의 동작, 카메라 움직임, 컷 전환을 유지한 재현 프롬프트를 작성해 주세요. 장면 목록과 소요 시간 보고서도 함께 주세요.
```

작업마다 별도 폴더가 생깁니다. `report.html`에서 장면과 프롬프트를, `timing.html`에서 소요 시간과 기록된 오류를 확인하세요. 에이전트는 `VIDEO.md`를 읽습니다. 에이전트의 활동 기록이 없는 구간은 따로 표시합니다.

## 설치 및 점검

저장소 폴더에서 아래 명령을 실행하세요. Python 3.10 이상, FFmpeg, Bash가 필요합니다. Windows에서는 Git Bash를 사용할 수 있습니다.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Git으로 받은 복사본을 업데이트하려면 같은 폴더에서 `git pull --ff-only`를 실행한 뒤 위 명령을 다시 실행하고 새 세션을 여세요. 점검 도구는 스킬과 프로그램 버전을 비교하고 누락된 패키지와 중복 사본을 알려줍니다.

[수동 설치 및 문제 해결](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## 예시

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="혼합 미디어 클립" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D 설명 영상" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="제품 홍보 영상" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="뮤직비디오" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="언박싱" width="18%"></a>
</p>

## 리메이크

아래 비교 영상은 인물이나 배경을 바꾼 결과를 보여 주기 위해 별도로 제작한 예시입니다.

OiiOii가 WeChat 글에서 보여 준 리메이크 세 편을 골라 편마다 두 버전씩 만들었습니다. 하나는 OiiOii와 똑같이 바꾼 버전, 다른 하나는 주인공·배경·소품까지 바꾼 버전입니다.
GIF마다 원본, OiiOii 리메이크, 우리 리메이크, 요소 교체 버전 네 개가 동시에 재생됩니다.

<table>
<tr><td>
<b>부감 의상 체인지</b> · 12초<br>
같은 교체: 여성 → 남성, 의상 세 벌 → 거기 맞춘 남성복. 요소 교체: 중국식 서재에서 역사 한푸 세 벌을 갈아입는 소녀, 리모컨은 둥근 부채로.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">HD 비교 영상(오디오 포함)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">같은 순간 스틸컷</a>
</td></tr>
<tr><td>
<b>페이퍼 크래프트 / 수채화 애니메이션</b> · 30초<br>
같은 교체: 새 점토 소녀를 주인공으로. 요소 교체: 여우, 숲 → 산호초, 구름 → 별이 빛나는 하늘, 노을 → 오로라.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">HD 비교 영상(오디오 포함)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">같은 순간 스틸컷</a>
</td></tr>
<tr><td>
<b>핸드헬드 제품 영상</b> · 21초 · 11샷<br>
같은 교체: 오리지널 신제품, 영어 스티커 → 중국어 자막. 요소 교체: 분홍색 제품, 주방 → 캠핑 테이블, 새로운 재료.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">HD 비교 영상(오디오 포함)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">같은 순간 스틸컷</a>
</td></tr>
</table>

HD 비교 영상에는 원본 오디오를 썼습니다. 원본과 OiiOii 버전은 해당 글에서 가져왔고, 비교용으로만 보여 드립니다.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## FAQ

<details>
<summary>남의 영상을 그대로 다시 올려도 되나요?</summary>

안 됩니다. senlin-video는 영상의 구조, 템포, 기법을 배워서 내가 권리를 가진 소재로 다시 만들기 위한 도구입니다. 다른 사람의 영상, 음악, 캐릭터, 초상은 가져다 쓰지 마세요. 올릴 때는 플랫폼 규정과 지역별 AI 콘텐츠 표시 규정을 지켜 주세요.

</details>

## 문서

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## 커뮤니티

질문, 분석 사례, 리메이크 아이디어는 [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues)에 남겨 주세요.

## 크레딧

[REA (Reverse Engineer Anything)](https://github.com/morluto/rea)에서 영감을 받았습니다. 눈에 보이는 것에서 출발해 어떻게 만들었는지 거꾸로 따라가고, 모든 주장에는 근거를 달고, 측정으로 검증합니다.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
