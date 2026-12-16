<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Transforme um vídeo de referência em uma lista de planos e prompts para recriá-lo.**

O formato padrão dos prompts é **Seedance 2.5**. O planejamento não inicia a geração de vídeo.

Toda análise é escrita em **[VIDEO.md](https://videomd.github.io/videomd/)**, um formato aberto que agentes leem em níveis.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | Português | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Dá uma estrela no repo para mais gente achar o senlin-video!*

<img src="../docs/cases/demo.gif" width="440" alt="Mantenha os movimentos de câmera e o ritmo, trocando o produto.">

Mantenha os movimentos de câmera e o ritmo, trocando o produto.

</div>

## Primeiros passos

Envie esta mensagem ao OpenCode, ao Claude Code, ao Codex ou a outro agente que execute comandos. Troque o caminho de exemplo pelo do seu vídeo.

```text
Instale https://github.com/xiaokaikiss-cmd/senlin-video se necessário. Prepare os prompts para recriar /path/to/video.mp4 mantendo as ações, os movimentos de câmera e os cortes. Inclua os relatórios de planos e de tempo.
```

Cada tarefa tem sua própria pasta. Abra `report.html` para ver os planos e prompts e `timing.html` para consultar os tempos e os erros registrados. O agente pode ler `VIDEO.md`. Se a atividade do agente estiver indisponível, o relatório indica os intervalos sem dados.

## Instalação e verificação

Execute estes comandos na pasta do repositório com Python 3.10+, FFmpeg e Bash. No Windows, você pode usar o Git Bash.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Para atualizar uma cópia do Git, execute `git pull --ff-only`, repita os comandos acima e abra uma nova sessão. A verificação compara as versões da skill e do programa e avisa se houver dependências ausentes ou cópias duplicadas.

[Instalação manual e solução de problemas](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Exemplos

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Clipe misto" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="Explicativo em 3D" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Vídeo promocional de produto" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Videoclipe" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Unboxing" width="18%"></a>
</p>

## Remakes

Estes exemplos foram gerados separadamente para mostrar como trocar o protagonista ou o cenário.

Abaixo estão três remakes que a OiiOii mostrou nos artigos dela no WeChat. Fizemos duas versões de cada: uma com a mesma troca da OiiOii e outra que troca também o personagem, o cenário e os objetos.
Cada GIF roda quatro versões sincronizadas: original, remake da OiiOii, nosso remake, versão com elementos trocados.

<table>
<tr><td>
<b>Troca de roupa vista de cima</b> · 12 s<br>
Mesma troca: mulher → homem, três looks → roupas masculinas equivalentes. Troca de elementos: uma garota com três trajes Hanfu históricos num escritório chinês; o controle remoto vira um leque redondo.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">Vídeo comparativo em HD (com áudio)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">quadros do mesmo instante</a>
</td></tr>
<tr><td>
<b>Animação em papel / aquarela</b> · 30 s<br>
Mesma troca: uma nova garota de massinha como protagonista. Troca de elementos: uma raposa; floresta → recife de coral, nuvens → céu estrelado, pôr do sol → aurora.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">Vídeo comparativo em HD (com áudio)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">quadros do mesmo instante</a>
</td></tr>
<tr><td>
<b>Vídeo de produto na mão</b> · 21 s · 11 planos<br>
Mesma troca: um produto novo, original; adesivo em inglês → legenda em chinês. Troca de elementos: produto rosa, cozinha → mesa de camping, novos ingredientes.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">Vídeo comparativo em HD (com áudio)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">quadros do mesmo instante</a>
</td></tr>
</table>

Os vídeos comparativos em HD usam o áudio original. Os originais e as versões da OiiOii foram tirados dos artigos e estão aqui só para comparação.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## Perguntas frequentes

<details>
<summary>Posso só repostar o vídeo de outra pessoa?</summary>

Não. O senlin-video serve para aprender a estrutura, o ritmo e as técnicas de um vídeo e depois refazer com material que você tem direito de usar. Não reaproveite imagens, músicas, personagens nem a imagem de outras pessoas. Na hora de publicar, siga as regras da plataforma e as exigências locais de identificação de conteúdo gerado por IA.

</details>

## Documentação

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Comunidade

Dúvidas, análises e ideias de remake: [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Créditos

Inspirado no [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): partir do que se vê para chegar em como foi feito, sustentar cada afirmação com evidência e verificar medindo.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
