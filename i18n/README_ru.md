<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Подготовьте покадровый план и промпты для воссоздания видео по образцу.**

По умолчанию используется формат промптов **Seedance 2.5**. Подготовка плана не запускает генерацию видео.

Каждый разбор записывается в формате **[VIDEO.md](https://videomd.github.io/videomd/)** — открытом формате, который агенты читают по уровням.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | Русский | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Поставьте звезду — так о senlin-video узнает больше людей.*

<img src="../docs/cases/demo.gif" width="440" alt="Сохраните движение камеры и ритм, заменив товар.">

Сохраните движение камеры и ритм, заменив товар.

</div>

## Быстрый старт

Отправьте сообщение в OpenCode, Claude Code, Codex или другой агент, умеющий выполнять команды. Замените путь из примера на путь к своему видео.

```text
Если нужно, установи https://github.com/xiaokaikiss-cmd/senlin-video и подготовь промпты для воссоздания /path/to/video.mp4 с теми же действиями, движениями камеры и монтажными склейками. Приложи раскадровку и отчёт о времени.
```

У каждой задачи своя папка. Откройте `report.html` для просмотра планов и промптов, `timing.html` для просмотра времени и зарегистрированных ошибок. Агент может читать `VIDEO.md`. Если сведения о работе агента недоступны, отчёт отметит промежутки без данных.

## Установка и проверка

Запустите команды в каталоге репозитория. Нужны Python 3.10+, FFmpeg и Bash. В Windows подойдёт Git Bash.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Чтобы обновить копию Git, выполните в ней `git pull --ff-only`, повторите команды и откройте новый сеанс. Проверка сравнит версии навыка и программы, сообщит об отсутствующих зависимостях и дубликатах.

[Ручная установка и решение проблем](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Примеры

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Смешанный ролик" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D-научпоп" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Промо продукта" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Музыкальный клип" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Распаковка" width="18%"></a>
</p>

## Ремейки

Эти примеры подготовлены отдельно и показывают, как заменить героя или обстановку.

Ниже — три ремейка, которые OiiOii показывала в своих статьях в WeChat. Для каждого мы сделали две версии: с той же заменой, что у OiiOii, и ещё одну, где заменены также герой, обстановка и реквизит.
В каждом GIF синхронно идут четыре версии: оригинал, ремейк OiiOii, наш ремейк и версия с заменой элементов.

<table>
<tr><td>
<b>Переодевание, вид сверху</b> · 12 с<br>
Та же замена: женщина → мужчина, три наряда → подходящая мужская одежда. Замена элементов: девушка в трёх исторических ханьфу в китайском кабинете, пульт превращается в круглый веер.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">Видео для сравнения в HD (со звуком)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">кадры в один и тот же момент</a>
</td></tr>
<tr><td>
<b>Анимация в стиле бумажной аппликации / акварели</b> · 30 с<br>
Та же замена: главная героиня — новая пластилиновая девочка. Замена элементов: лиса; лес → коралловый риф, облака → звёздное небо, закат → северное сияние.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">Видео для сравнения в HD (со звуком)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">кадры в один и тот же момент</a>
</td></tr>
<tr><td>
<b>Видео с товаром в руках</b> · 21 с · 11 кадров<br>
Та же замена: новый оригинальный товар, английский стикер → китайская подпись. Замена элементов: розовый товар, кухня → походный столик, другие ингредиенты.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">Видео для сравнения в HD (со звуком)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">кадры в один и тот же момент</a>
</td></tr>
</table>

В HD-видео для сравнения звук оригинальный. Оригиналы и версии OiiOii взяты из статей и показаны только для сравнения.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## FAQ

<details>
<summary>Можно просто перезалить чужое видео?</summary>

Нет. senlin-video нужен, чтобы разобраться в структуре, темпе и приёмах ролика, а потом переснять его на материале, на который у вас есть права. Не используйте чужие кадры, музыку, персонажей и внешность. При публикации соблюдайте правила платформ и местные требования к маркировке ИИ-контента.

</details>

## Документация

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Сообщество

Вопросы, разборы и идеи для ремейков — в [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Благодарности

Вдохновлено [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): идти от того, что видно, к тому, как это сделано, подкреплять каждое утверждение доказательствами и проверять замерами.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
