<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**নমুনা ভিডিও থেকে শটের তালিকা ও ভিডিওটি নতুন করে তৈরির প্রম্পট পান।**

ডিফল্ট প্রম্পট ফরম্যাট **Seedance 2.5**। পরিকল্পনা তৈরির সময় স্বয়ংক্রিয়ভাবে ভিডিও তৈরি শুরু হয় না।

প্রতিটি বিশ্লেষণ লেখা হয় **[VIDEO.md](https://videomd.github.io/videomd/)** ফরম্যাটে: একটি ওপেন ফরম্যাট, যা এজেন্ট স্তরে স্তরে পড়ে।

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | [Tiếng Việt](README_vi.md) | বাংলা | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *কাজে লাগলে রিপোতে একটা Star দিন, তাতে আরও মানুষ senlin-video খুঁজে পাবে!*

<img src="../docs/cases/demo.gif" width="440" alt="ক্যামেরার গতি আর ছন্দ বজায় রেখে পণ্য বদলানোর উদাহরণ।">

ক্যামেরার গতি আর ছন্দ বজায় রেখে পণ্য বদলানোর উদাহরণ।

</div>

## দ্রুত শুরু

উদাহরণের ফাইল পাথের জায়গায় আপনার ভিডিওর পাথ বসিয়ে নিচের অনুরোধটি OpenCode, Claude Code, Codex বা কমান্ড চালাতে পারে এমন কোনো এজেন্টকে পাঠান।

```text
প্রয়োজনে https://github.com/xiaokaikiss-cmd/senlin-video ইনস্টল করো। /path/to/video.mp4 এর দৃশ্যের কাজ, ক্যামেরার গতি ও কাটের সময় বজায় রেখে ভিডিওটি আবার তৈরির প্রম্পট লেখো। সঙ্গে শটের তালিকা ও সময়ের রিপোর্ট দাও।
```

প্রতিটি কাজের নিজস্ব ফোল্ডার থাকে। শট ও প্রম্পটের জন্য `report.html` এবং সময় ও নথিভুক্ত ত্রুটির জন্য `timing.html` খুলুন। এজেন্ট `VIDEO.md` পড়তে পারে। এজেন্টের কাজের তথ্য পাওয়া না গেলে রিপোর্টে সেই সময়ের ব্যবধান চিহ্নিত করা হয়।

## ইনস্টল ও যাচাই

রিপোজিটরির ফোল্ডারে নিচের কমান্ডগুলো চালান। Python 3.10+, FFmpeg ও Bash লাগবে। Windows-এ Git Bash ব্যবহার করতে পারেন।

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Git কপি আপডেট করতে একই ফোল্ডারে `git pull --ff-only` চালিয়ে ওপরের কমান্ডগুলো আবার চালান এবং নতুন সেশন খুলুন। যাচাইয়ের সময় স্কিল ও প্রোগ্রামের সংস্করণ মিলিয়ে দেখা হয় এবং একাধিক কপি বা কোনো প্যাকেজের ঘাটতি থাকলে জানানো হয়।

[হাতে ইনস্টল ও সমস্যা সমাধান](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## উদাহরণ

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="মিশ্র মিডিয়ার ক্লিপ" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="3D এক্সপ্লেইনার" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="প্রোডাক্ট প্রোমো" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="মিউজিক ভিডিও" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="আনবক্সিং" width="18%"></a>
</p>

## রিমেক

মূল চরিত্র বা পরিবেশ বদলালে কেমন দেখায় তা বোঝানোর জন্য এই উদাহরণগুলো আলাদাভাবে তৈরি করা হয়েছিল।

নিচের তিনটি রিমেক OiiOii তাদের WeChat আর্টিকেলে দেখিয়েছিল। প্রতিটির আমরা দুটি ভার্সন বানিয়েছি: একটিতে OiiOii-র মতোই বদল, আরেকটিতে চরিত্র, পরিবেশ আর প্রপসও বদলানো।
প্রতিটি GIF-এ চারটি ভার্সন একসাথে চলে: মূল ভিডিও, OiiOii-র রিমেক, আমাদের রিমেক আর উপাদান-বদলানো ভার্সন।

<table>
<tr><td>
<b>ওপর থেকে তোলা পোশাক বদল</b> · ১২ সেকেন্ড<br>
একই বদল: নারী → পুরুষ, তিনটি পোশাক → মানানসই পুরুষদের পোশাক। উপাদান বদল: চীনা পড়ার ঘরে তিনটি ঐতিহাসিক হানফু পোশাকে এক মেয়ে; রিমোটটি হয়ে যায় গোল হাতপাখা।<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">HD তুলনামূলক ভিডিও (অডিওসহ)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">একই মুহূর্তের স্থিরচিত্র</a>
</td></tr>
<tr><td>
<b>কাগজের কারুকাজ / জলরঙের অ্যানিমেশন</b> · ৩০ সেকেন্ড<br>
একই বদল: প্রধান চরিত্রে নতুন একটি মাটির পুতুল-মেয়ে। উপাদান বদল: একটি শিয়াল; বন → প্রবালপ্রাচীর, মেঘ → তারাভরা আকাশ, সূর্যাস্ত → মেরুজ্যোতি।<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">HD তুলনামূলক ভিডিও (অডিওসহ)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">একই মুহূর্তের স্থিরচিত্র</a>
</td></tr>
<tr><td>
<b>হাতে ধরা প্রোডাক্ট ভিডিও</b> · ২১ সেকেন্ড · ১১টি শট<br>
একই বদল: একেবারে নতুন একটি প্রোডাক্ট, ইংরেজি স্টিকার → চীনা ক্যাপশন। উপাদান বদল: গোলাপি প্রোডাক্ট, রান্নাঘর → ক্যাম্পিং টেবিল, নতুন উপকরণ।<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">HD তুলনামূলক ভিডিও (অডিওসহ)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">একই মুহূর্তের স্থিরচিত্র</a>
</td></tr>
</table>

HD তুলনামূলক ভিডিওগুলোতে মূল অডিও রাখা হয়েছে। মূল ভিডিও আর OiiOii-র ভার্সনগুলো ওই আর্টিকেল থেকে নেওয়া, শুধু তুলনার জন্য দেখানো হয়েছে।

## স্টার হিস্ট্রি

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## সাধারণ প্রশ্ন

<details>
<summary>অন্যের ভিডিও কি সরাসরি আবার পোস্ট করতে পারি?</summary>

না। senlin-video একটি ভিডিওর গঠন, গতি আর কৌশল শেখার জন্য, তারপর যে ম্যাটেরিয়ালের অধিকার আপনার আছে তা দিয়ে আবার বানানোর জন্য। অন্যের ফুটেজ, মিউজিক, চরিত্র বা চেহারা আবার ব্যবহার করবেন না। প্রকাশ করার সময় প্ল্যাটফর্মের নিয়ম আর আপনার দেশের AI কনটেন্ট লেবেলিংয়ের নিয়ম মেনে চলুন।

</details>

## ডকুমেন্টেশন

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## কমিউনিটি

প্রশ্ন, বিশ্লেষণ আর রিমেকের আইডিয়া: [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues)।

## কৃতজ্ঞতা

অনুপ্রেরণা [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): যা দেখছেন সেখান থেকে পেছনে গিয়ে বের করা কীভাবে বানানো হয়েছে, প্রতিটি দাবির পেছনে প্রমাণ রাখা, আর মেপে যাচাই করা।

সাউন্ড আলাদা করতে কণ্ঠ আর মিউজিকের জন্য [UVR MDX-Net](https://github.com/TRvlvr/model_repo) এবং সাউন্ড ইফেক্টের জন্য [BandIt v2](https://github.com/kwatcharasupat/bandit-v2) (Watcharasupat, Wu ও Orife; ওয়েট CC BY-SA 4.0) ব্যবহার করা হয়। দুটি মডেলই প্রথমবার ব্যবহারের সময় ডাউনলোড হয়, এই রিপোর অংশ নয়।

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
