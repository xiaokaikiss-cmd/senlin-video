<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Convierte tu vídeo de referencia en una lista de planos e instrucciones para recrearlo.**

El formato predeterminado de los prompts es **Seedance 2.5**. La planificación no inicia la generación de vídeo.

Cada análisis se escribe en **[VIDEO.md](https://videomd.github.io/videomd/)**, un formato abierto que los agentes leen por niveles.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | Español | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Si te sirve, dale una estrella: así más gente encuentra senlin-video.*

<img src="../docs/cases/demo.gif" width="440" alt="Conserva el movimiento de cámara y el ritmo, y cambia el producto.">

Conserva el movimiento de cámara y el ritmo, y cambia el producto.

</div>

## Inicio rápido

Envía este mensaje a OpenCode, Claude Code, Codex u otro agente que pueda ejecutar comandos. Sustituye la ruta de ejemplo por la de tu vídeo.

```text
Instala https://github.com/xiaokaikiss-cmd/senlin-video si hace falta. Prepara prompts para recrear /path/to/video.mp4 con las mismas acciones, movimientos de cámara y cortes. Incluye los informes de planos y tiempos.
```

Cada tarea tiene su propia carpeta. Abre `report.html` para consultar los planos y los prompts, y `timing.html` para ver los tiempos y errores registrados. El agente puede leer `VIDEO.md`. Si no hay datos de actividad del agente, los intervalos sin medir quedan señalados.

## Instalación y comprobación

Ejecuta estos comandos en el repositorio con Python 3.10+, FFmpeg y Bash. En Windows puedes usar Git Bash.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Para actualizar una copia de Git, ejecuta `git pull --ff-only` en ella, repite los comandos y abre una sesión nueva. La comprobación compara las versiones de la habilidad y el programa, y avisa si faltan dependencias o hay copias duplicadas.

[Instalación manual y resolución de problemas](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Ejemplos

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Clip mixto" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="Vídeo explicativo en 3D" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Vídeo promocional de producto" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Videoclip" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Unboxing" width="18%"></a>
</p>

## Remakes

Estos ejemplos se generaron por separado para mostrar cómo cambiar el sujeto o el entorno.

Abajo hay tres remakes que OiiOii enseñó en sus artículos de WeChat. De cada uno hicimos dos versiones: una con el mismo cambio que hizo OiiOii y otra que además cambia el protagonista, el escenario y el atrezo.
Cada GIF muestra las cuatro versiones a la vez: original, remake de OiiOii, nuestro remake y la versión con los elementos cambiados.

<table>
<tr><td>
<b>Cambio de ropa en plano cenital</b> · 12 s<br>
Mismo cambio: mujer → hombre, tres conjuntos → su equivalente en ropa de hombre. Cambio de elementos: una chica con tres trajes tradicionales Hanfu en un estudio de estilo chino; el mando a distancia se convierte en un abanico redondo.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">Vídeo comparativo en HD (con audio)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">fotogramas del mismo instante</a>
</td></tr>
<tr><td>
<b>Animación de papel / acuarela</b> · 30 s<br>
Mismo cambio: otra chica de plastilina como protagonista. Cambio de elementos: un zorro; bosque → arrecife de coral, nubes → cielo estrellado, atardecer → aurora.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">Vídeo comparativo en HD (con audio)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">fotogramas del mismo instante</a>
</td></tr>
<tr><td>
<b>Vídeo de producto en mano</b> · 21 s · 11 planos<br>
Mismo cambio: un producto nuevo y propio, sticker en inglés → subtítulo en chino. Cambio de elementos: producto rosa, cocina → mesa de camping, ingredientes nuevos.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">Vídeo comparativo en HD (con audio)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">fotogramas del mismo instante</a>
</td></tr>
</table>

Los vídeos comparativos en HD llevan el audio original. Los originales y las versiones de OiiOii salen de esos artículos y se incluyen solo para comparar.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## Preguntas frecuentes

<details>
<summary>¿Puedo resubir sin más el vídeo de otra persona?</summary>

No. senlin-video sirve para aprender de un vídeo su estructura, su ritmo y sus técnicas, y luego rehacerlo con material sobre el que tengas derechos. No reutilices las imágenes, la música, los personajes ni la imagen de otras personas. Cuando publiques, cumple las normas de la plataforma y lo que exija la ley de tu país sobre etiquetar contenido generado con IA.

</details>

## Documentación

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Comunidad

Para dudas, análisis e ideas de remake: [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Créditos

Inspirado en [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): partir de lo que se ve para llegar a cómo se hizo, respaldar cada afirmación con pruebas y comprobarlo midiendo.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
