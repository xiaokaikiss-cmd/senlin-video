<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Referans videodan bir çekim listesi ve videoyu yeniden oluşturmak için istemler hazırlayın.**

Varsayılan istem biçimi **Seedance 2.5**. Plan hazırlanırken video üretimi otomatik olarak başlamaz.

Her çözümleme, ajanların katman katman okuduğu açık bir format olan **[VIDEO.md](https://videomd.github.io/videomd/)** ile yazılır.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | [বাংলা](README_bn.md) | Türkçe

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *senlin-video'yu daha çok kişinin bulmasına yardım et: bu repoya bir yıldız ver!*

<img src="../docs/cases/demo.gif" width="440" alt="Kamera hareketleri ve ritim aynı kalırken ürün değişir.">

Kamera hareketleri ve ritim aynı kalırken ürün değişir.

</div>

## Hızlı başlangıç

Örnek yolu videonuzun yoluyla değiştirip aşağıdaki isteği OpenCode, Claude Code, Codex veya komut çalıştırabilen başka bir ajana gönderin.

```text
Gerekirse https://github.com/xiaokaikiss-cmd/senlin-video kur. /path/to/video.mp4 için hareketleri, kamera kullanımını ve kesmeleri koruyan yeniden yapım istemleri hazırla. Çekim listesini ve süre raporunu da ekle.
```

Her görev için ayrı bir klasör oluşturulur. Çekimler ve istemler için `report.html`, süreler ve kayıtlı hatalar için `timing.html` dosyasını açın. Ajan `VIDEO.md` dosyasını okuyabilir. Ajanın etkinlik bilgisi yoksa raporda bu aralıklar işaretlenir.

## Kurulum ve kontrol

Bu komutları depo dizininde Python 3.10+, FFmpeg ve Bash ile çalıştırın. Windows’ta Git Bash kullanabilirsiniz.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Git kopyasını güncellemek için aynı dizinde `git pull --ff-only` çalıştırın, yukarıdaki komutları tekrarlayın ve yeni bir oturum açın. Kontrol aracı beceri ve program sürümlerini karşılaştırır, eksik bağımlılıkları ve yinelenen kopyaları bildirir.

[Elle kurulum ve sorun giderme](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Örnekler

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Karma klip" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D anlatım videosu" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Ürün tanıtımı" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Müzik videosu" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Kutu açılışı" width="18%"></a>
</p>

## Yeniden yapımlar

Bu karşılaştırmalar, özne veya ortam değişikliğini göstermek için ayrıca hazırlanmıştır.

Aşağıda OiiOii'nin WeChat makalelerinde gösterdiği üç yeniden yapım var. Her birinin iki versiyonunu yaptık: biri OiiOii ile aynı değişiklikle, diğeri ayrıca konuyu, mekânı ve aksesuarları da değiştirerek.
Her GIF dört versiyonu senkronize oynatır: orijinal, OiiOii'nin yeniden yapımı, bizim yeniden yapımımız ve öğe değiştirilmiş versiyon.

<table>
<tr><td>
<b>Tepeden kıyafet değişimi</b> · 12 sn<br>
Aynı değişiklik: kadın → erkek, üç kıyafet → uyumlu erkek kıyafetleri. Öğe değişikliği: Çin tarzı bir çalışma odasında üç tarihî Hanfu kıyafeti giyen bir kız; kumanda yuvarlak bir yelpazeye dönüşüyor.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">HD karşılaştırma videosu (sesli)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">aynı andaki kareler</a>
</td></tr>
<tr><td>
<b>Kâğıt işi / suluboya animasyon</b> · 30 sn<br>
Aynı değişiklik: başrolde yeni bir kil kız. Öğe değişikliği: bir tilki; orman → mercan resifi, bulutlar → yıldızlı gökyüzü, gün batımı → kutup ışıkları.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">HD karşılaştırma videosu (sesli)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">aynı andaki kareler</a>
</td></tr>
<tr><td>
<b>Elde ürün videosu</b> · 21 sn · 11 çekim<br>
Aynı değişiklik: özgün yeni bir ürün, İngilizce çıkartma → Çince altyazı. Öğe değişikliği: pembe ürün, mutfak → kamp masası, yeni malzemeler.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">HD karşılaştırma videosu (sesli)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">aynı andaki kareler</a>
</td></tr>
</table>

HD karşılaştırma videoları orijinal sesi kullanır. Orijinaller ve OiiOii versiyonları makalelerden alınmıştır ve yalnızca karşılaştırma amacıyla gösterilmektedir.

## Yıldız geçmişi

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## SSS

<details>
<summary>Başkasının videosunu doğrudan yeniden paylaşabilir miyim?</summary>

Hayır. senlin-video bir videonun yapısını, temposunu ve tekniklerini öğrenmek, sonra onu hakkına sahip olduğun materyalle yeniden yapmak içindir. Başkalarının görüntülerini, müziğini, karakterlerini ya da suretini yeniden kullanma. Yayınlarken platform kurallarına ve yerel yapay zekâ içeriği etiketleme gerekliliklerine uy.

</details>

## Belgeler

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Topluluk

Sorular, çözümlemeler ve yeniden yapım fikirleri: [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Teşekkürler

[REA (Reverse Engineer Anything)](https://github.com/morluto/rea)'dan ilham alındı: gördüğünden nasıl yapıldığına geri doğru çalış, her iddiayı kanıtla destekle ve ölçerek doğrula.

Ses ayırma; konuşma ve müzik için [UVR MDX-Net](https://github.com/TRvlvr/model_repo), ses efektleri için [BandIt v2](https://github.com/kwatcharasupat/bandit-v2) (Watcharasupat, Wu ve Orife; ağırlıklar CC BY-SA 4.0) kullanır. İki model de ilk kullanımda indirilir ve bu reponun parçası değildir.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
