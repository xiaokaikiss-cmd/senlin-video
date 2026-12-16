<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Erstelle aus einem Referenzvideo eine Liste der Einstellungen und Prompts für das Remake.**

Das Standardformat für Prompts ist **Seedance 2.5**. Die Planung startet keine Videogenerierung.

Jede Analyse wird im Format **[VIDEO.md](https://videomd.github.io/videomd/)** geschrieben, einem offenen Format, das Agenten Ebene für Ebene lesen.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | Deutsch | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Mit einem Stern hilfst du, dass mehr Leute senlin-video finden.*

<img src="../docs/cases/demo.gif" width="440" alt="Kameraführung und Rhythmus bleiben gleich, das Produkt wechselt.">

Kameraführung und Rhythmus bleiben gleich, das Produkt wechselt.

</div>

## Schnellstart

Sende die folgende Anfrage mit deinem Dateipfad an OpenCode, Claude Code, Codex oder einen anderen Agenten, der Befehle ausführen kann.

```text
Installiere bei Bedarf https://github.com/xiaokaikiss-cmd/senlin-video und erstelle Prompts für ein Remake von /path/to/video.mp4 mit denselben Bewegungen, Kamerafahrten und Schnitten. Liefere die Einstellungsübersicht und den Zeitbericht mit.
```

Jede Aufgabe hat einen eigenen Ordner. `report.html` enthält die Einstellungen und Prompts, `timing.html` die Laufzeiten und erfassten Fehler. Der Agent kann `VIDEO.md` lesen. Fehlen Aktivitätsdaten des Agenten, sind die Zeitlücken gekennzeichnet.

## Installation und Prüfung

Führe die Befehle mit Python 3.10+, FFmpeg und Bash im Repository aus. Unter Windows kannst du Git Bash verwenden.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Für ein Update einer Git-Kopie führe dort `git pull --ff-only` aus, wiederhole die Befehle und öffne eine neue Sitzung. Die Prüfung vergleicht die Versionen von Skill und Programm und meldet fehlende Abhängigkeiten und doppelte Kopien.

[Manuelle Installation und Fehlerbehebung](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Beispiele

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Gemischter Clip" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D-Erklärvideo" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Produktvideo" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Musikvideo" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Unboxing" width="18%"></a>
</p>

## Remakes

Diese separat erstellten Beispiele zeigen, wie sich Motiv oder Umgebung austauschen lassen.

Unten drei Remakes, die OiiOii in seinen WeChat-Artikeln gezeigt hat. Zu jedem haben wir zwei Versionen gebaut: eine mit demselben Tausch wie bei OiiOii und eine, in der zusätzlich Hauptfigur, Umgebung und Requisiten getauscht sind.
Jedes GIF zeigt vier Versionen synchron: Original, OiiOii-Remake, unser Remake und die Version mit getauschten Elementen.

<table>
<tr><td>
<b>Outfitwechsel von oben</b> · 12 s<br>
Gleicher Tausch: Frau → Mann, drei Outfits → passende Herrenmode. Elemente getauscht: ein Mädchen in drei historischen Hanfu-Outfits in einem chinesischen Studierzimmer; die Fernbedienung wird zu einem runden Fächer.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">HD-Vergleichsvideo (mit Ton)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">Standbilder vom selben Moment</a>
</td></tr>
<tr><td>
<b>Papier- / Aquarell-Animation</b> · 30 s<br>
Gleicher Tausch: ein neues Knetmädchen als Hauptfigur. Elemente getauscht: ein Fuchs; Wald → Korallenriff, Wolken → Sternenhimmel, Sonnenuntergang → Polarlicht.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">HD-Vergleichsvideo (mit Ton)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">Standbilder vom selben Moment</a>
</td></tr>
<tr><td>
<b>Produktvideo aus der Hand</b> · 21 s · 11 Shots<br>
Gleicher Tausch: ein eigenes, neues Produkt; englischer Sticker → chinesische Bildunterschrift. Elemente getauscht: rosa Produkt, Küche → Campingtisch, neue Zutaten.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">HD-Vergleichsvideo (mit Ton)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">Standbilder vom selben Moment</a>
</td></tr>
</table>

Die HD-Vergleichsvideos laufen mit dem Originalton. Originale und OiiOii-Versionen stammen aus den Artikeln und sind nur zum Vergleich dabei.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## FAQ

<details>
<summary>Kann ich einfach fremde Videos neu hochladen?</summary>

Nein. senlin-video ist dafür gedacht, Aufbau, Tempo und Technik eines Videos zu verstehen und es dann mit Material nachzubauen, an dem du die Rechte hast. Fremdes Filmmaterial, fremde Musik, Figuren oder das Abbild anderer Personen sind tabu. Beim Veröffentlichen gelten die Regeln der Plattform und die Kennzeichnungspflichten für KI-Inhalte in deinem Land.

</details>

## Dokumentation

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Community

Fragen, Analysen und Remake-Ideen gehören in die [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Danksagung

Inspiriert von [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): vom Sichtbaren aus zurückverfolgen, wie es entstanden ist, jede Aussage mit Belegen untermauern und per Messung überprüfen.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
