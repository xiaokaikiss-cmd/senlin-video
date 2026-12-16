<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**参考動画をカットごとに整理し、再現用のプロンプトを作成します。**

標準のプロンプト形式は **Seedance 2.5** です。プラン作成時に動画生成は実行しません。

分解結果は **[VIDEO.md](https://videomd.github.io/videomd/)** 形式で出力します。エージェントが階層ごとに読める、動画分解のオープンフォーマットです。

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | 日本語 | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *役に立ったら Star してもらえると、senlin-video がもっと多くの人に届きます*

<img src="../docs/cases/demo.gif" width="440" alt="カメラの動きやテンポを保ちながら、商品を入れ替えた例です。">

カメラの動きやテンポを保ちながら、商品を入れ替えた例です。

</div>

## クイックスタート

OpenCode、Claude Code、Codex など、コマンドを実行できるエージェントに以下のように依頼します。パスは実際の動画ファイルに合わせてください。

```text
必要なら https://github.com/xiaokaikiss-cmd/senlin-video をインストールし、/path/to/video.mp4 の動作、カメラワーク、カットのタイミングを保った再現用プロンプトを作ってください。カット一覧と所要時間のレポートも添えてください。
```

タスクごとに専用フォルダーが作られます。`report.html` ではカット一覧とプロンプト、`timing.html` では各工程の時間と記録されたエラーを確認できます。`VIDEO.md` はエージェント用です。エージェントの動作記録が得られない区間は未計測と表示されます。

## インストールと動作確認

リポジトリのディレクトリで以下を実行してください。Python 3.10 以上、FFmpeg、Bash が必要です。Windows では Git Bash を利用できます。

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Git で取得した場合は、同じ場所で `git pull --ff-only` を実行してから上のコマンドを再実行し、新しいセッションを開きます。スキルとプログラムのバージョンを比較し、依存パッケージの不足や重複したコピーを確認できます。

[手動インストールとトラブル対処](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## 事例

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="混合メディアのクリップ" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D の解説動画" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="製品プロモーション動画" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="ミュージックビデオ" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="開封動画" width="18%"></a>
</p>

## リメイク

以下の比較例は、人物や背景を入れ替えたときの違いを示すために別途制作したものです。

題材は、OiiOii が WeChat の記事で紹介していた 3 本のリメイクです。それぞれ 2 バージョン作りました。OiiOii と同じ差し替えをしたものと、被写体・舞台・小道具までまとめて差し替えたものです。
各 GIF では、元動画、OiiOii のリメイク、こちらのリメイク、要素差し替え版の 4 つを同時に再生しています。

<table>
<tr><td>
<b>俯瞰での着替え</b> · 12 秒<br>
同じ差し替え：女性 → 男性、服 3 着 → それに対応する紳士服。要素差し替え：中国風の書斎で、歴史的な漢服 3 着を着る女の子。リモコンは丸い団扇に。<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">HD 比較動画（音声あり）</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">同じ瞬間の静止画</a>
</td></tr>
<tr><td>
<b>ペーパークラフト / 水彩アニメ</b> · 30 秒<br>
同じ差し替え：主人公を新しい粘土の女の子に。要素差し替え：キツネに。森 → サンゴ礁、雲 → 星空、夕焼け → オーロラ。<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">HD 比較動画（音声あり）</a> · <a href="../docs/cases/remake/paper_sheet.jpg">同じ瞬間の静止画</a>
</td></tr>
<tr><td>
<b>手持ちの商品紹介動画</b> · 21 秒 · 11 ショット<br>
同じ差し替え：オリジナルの新商品に、英語のステッカー → 中国語の字幕。要素差し替え：ピンクの商品、キッチン → キャンプのテーブル、食材も変更。<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">HD 比較動画（音声あり）</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">同じ瞬間の静止画</a>
</td></tr>
</table>

HD 比較動画の音声は元動画のものです。元動画と OiiOii 版は記事から引用しており、比較のためだけに載せています。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## FAQ

<details>
<summary>他人の動画をそのまま転載してもいい？</summary>

ダメです。senlin-video は、動画の構成やテンポ、テクニックを学んで、権利のある素材で作り直すためのものです。他人の映像、音楽、キャラクター、肖像を使い回さないでください。公開するときは、各プラットフォームのルールと、地域ごとの AI コンテンツ表示の決まりに従ってください。

</details>

## ドキュメント

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## コミュニティ

質問や分解結果、リメイクのアイデアは [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues) へどうぞ。

## クレジット

[REA (Reverse Engineer Anything)](https://github.com/morluto/rea) から着想を得ています。目に見えるものから作り方をさかのぼり、主張にはすべて根拠を付け、測って確かめる、という考え方です。

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
