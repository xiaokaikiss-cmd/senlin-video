<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Transformez une vidéo de référence en un découpage et des prompts pour la recréer.**

Les prompts suivent par défaut le format **Seedance 2.5**. La préparation du plan ne lance aucune génération vidéo.

Chaque analyse est écrite au format **[VIDEO.md](https://videomd.github.io/videomd/)**, un format ouvert que les agents lisent niveau par niveau.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | Français | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Une étoile sur le dépôt aide d'autres gens à découvrir senlin-video !*

<img src="../docs/cases/demo.gif" width="440" alt="Conservez les mouvements de caméra et le rythme en changeant de produit.">

Conservez les mouvements de caméra et le rythme en changeant de produit.

</div>

## Démarrage rapide

Demandez à un agent capable d’exécuter des commandes, comme OpenCode, Claude Code ou Codex, de préparer le plan à partir de votre fichier.

```text
Installe https://github.com/xiaokaikiss-cmd/senlin-video si nécessaire. Prépare les prompts pour recréer /path/to/video.mp4 en conservant les actions, les mouvements de caméra et les coupes. Joins le découpage et le relevé des durées.
```

Chaque tâche possède son dossier. Consultez `report.html` pour les plans et prompts, et `timing.html` pour les durées et les erreurs enregistrées. L’agent peut lire `VIDEO.md`. Les intervalles sans données d’activité de l’agent sont signalés.

## Installation et vérification

Exécutez ces commandes dans le dossier du dépôt avec Python 3.10+, FFmpeg et Bash. Sous Windows, vous pouvez utiliser Git Bash.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Pour mettre à jour une copie Git, lancez `git pull --ff-only`, répétez les commandes et ouvrez une nouvelle session. Le contrôle compare les versions de la compétence et du programme, puis signale les dépendances manquantes et les doublons.

[Installation manuelle et dépannage](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Exemples

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Clip multimédia mixte" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="Vidéo explicative 3D" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Vidéo promo produit" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Clip musical" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Déballage" width="18%"></a>
</p>

## Remakes

Ces exemples ont été réalisés séparément pour illustrer le remplacement du sujet ou du décor.

Voici trois remakes présentés par OiiOii dans ses articles WeChat. Pour chacun, nous avons fait deux versions : une avec le même remplacement qu'OiiOii, et une autre qui change aussi le sujet, le décor et les accessoires.
Chaque GIF fait défiler quatre versions en synchro : l'original, le remake d'OiiOii, le nôtre et la version avec éléments remplacés.

<table>
<tr><td>
<b>Changement de tenue vu du dessus</b> · 12 s<br>
Même remplacement : femme → homme, trois tenues → leurs équivalents masculins. Éléments remplacés : une jeune fille en trois tenues Hanfu historiques dans un cabinet d'étude chinois ; la télécommande devient un éventail rond.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">Vidéo comparative HD (avec son)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">images au même instant</a>
</td></tr>
<tr><td>
<b>Animation papier découpé / aquarelle</b> · 30 s<br>
Même remplacement : une nouvelle héroïne, une fille en pâte à modeler. Éléments remplacés : un renard ; forêt → récif corallien, nuages → ciel étoilé, coucher de soleil → aurore boréale.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">Vidéo comparative HD (avec son)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">images au même instant</a>
</td></tr>
<tr><td>
<b>Vidéo produit tenue à la main</b> · 21 s · 11 plans<br>
Même remplacement : un nouveau produit inventé, sticker en anglais → sous-titre en chinois. Éléments remplacés : produit rose, cuisine → table de camping, nouveaux ingrédients.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">Vidéo comparative HD (avec son)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">images au même instant</a>
</td></tr>
</table>

Les comparatifs HD utilisent le son d'origine. Les originaux et les versions d'OiiOii viennent des articles et ne sont montrés qu'à titre de comparaison.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## FAQ

<details>
<summary>Je peux republier telle quelle la vidéo de quelqu'un d'autre ?</summary>

Non. senlin-video sert à étudier la structure, le rythme et les techniques d'une vidéo, pour ensuite la refaire avec du matériel sur lequel vous avez les droits. Ne réutilisez pas les images, la musique, les personnages ou l'apparence d'autres personnes. Au moment de publier, respectez les règles des plateformes et les obligations locales d'étiquetage des contenus IA.

</details>

## Documentation

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Communauté

Questions, analyses et idées de remake : [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Remerciements

Inspiré de [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) : partir de ce qu'on voit pour remonter à la façon dont c'est fait, appuyer chaque affirmation sur des preuves, et vérifier par la mesure.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
