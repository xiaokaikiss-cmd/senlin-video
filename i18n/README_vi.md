<!-- Modified for senlin-video: updated remake workflow, installation, diagnostics, examples and branding. -->

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../docs/brand/logo-light.svg">
  <img src="../docs/brand/logo-dark.svg" width="450" alt="senlin-video">
</picture>

**Từ video tham khảo, lập danh sách cảnh quay và viết prompt để dựng lại video.**

Định dạng prompt mặc định là **Seedance 2.5**. Quá trình lập kế hoạch không tự động tạo video.

Mỗi bản phân tích được ghi theo định dạng **[VIDEO.md](https://videomd.github.io/videomd/)**, một định dạng mở mà agent đọc theo từng tầng.

[GitHub](https://github.com/xiaokaikiss-cmd/senlin-video) | [中文](README_zh.md) | [English](../README.md) | [Русский](README_ru.md) | [日本語](README_ja.md) | [한국어](README_ko.md) | [Español](README_es.md) | [Português](README_pt.md) | [Français](README_fr.md) | [Deutsch](README_de.md) | Tiếng Việt | [বাংলা](README_bn.md) | [Türkçe](README_tr.md)

[![Stars](https://img.shields.io/github/stars/xiaokaikiss-cmd/senlin-video?style=flat)](https://github.com/xiaokaikiss-cmd/senlin-video/stargazers)
![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue)
![Agent](https://img.shields.io/badge/runs%20in-Claude%20Code%20%7C%20Codex-8A2BE2)
[![Output: VIDEO.md](https://img.shields.io/badge/output-VIDEO.md-3d4fd6)](https://videomd.github.io/videomd/)

[![Download ZIP](https://img.shields.io/badge/Download-ZIP-181717?logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video/archive/refs/heads/main.zip)

[![GitHub](https://img.shields.io/badge/GitHub-senlin--video-6644D8?style=for-the-badge&logo=github)](https://github.com/xiaokaikiss-cmd/senlin-video)

⭐ *Thấy hữu ích thì tặng repo một Star để nhiều người biết đến senlin-video hơn nhé!*

<img src="../docs/cases/demo.gif" width="440" alt="Giữ chuyển động máy quay và nhịp dựng, thay đổi sản phẩm.">

Giữ chuyển động máy quay và nhịp dựng, thay đổi sản phẩm.

</div>

## Bắt đầu nhanh

Hãy thay đường dẫn mẫu bằng đường dẫn video của bạn rồi gửi yêu cầu sau cho OpenCode, Claude Code, Codex hoặc một agent có thể chạy lệnh.

```text
Nếu cần, hãy cài https://github.com/xiaokaikiss-cmd/senlin-video rồi viết prompt để dựng lại /path/to/video.mp4 với các hành động, chuyển động máy quay và nhịp cắt như bản gốc. Gửi kèm danh sách cảnh và báo cáo thời gian.
```

Mỗi tác vụ có thư mục riêng. Mở `report.html` để xem các cảnh và prompt, `timing.html` để xem thời gian và các lỗi đã ghi nhận. Agent có thể đọc `VIDEO.md`. Báo cáo đánh dấu những khoảng không có dữ liệu hoạt động của agent.

## Cài đặt và kiểm tra

Chạy các lệnh sau trong thư mục kho mã với Python 3.10+, FFmpeg và Bash. Trên Windows có thể dùng Git Bash.

```bash
bash scripts/install_skill.sh
rea-video doctor --skill-dir ./skills/rea-video
```

Để cập nhật bản sao Git, chạy `git pull --ff-only` trong thư mục đó rồi chạy lại các lệnh trên và mở phiên mới. Công cụ sẽ đối chiếu phiên bản kỹ năng và chương trình, đồng thời báo các thư viện còn thiếu và các bản trùng lặp.

[Cài đặt thủ công và khắc phục sự cố](../skills/rea-video/references/setup.md)

[Codex / OpenCode · agent-trace](../scripts/agent-trace.md)

## Các ví dụ

<p>
<a href="../docs/cases/videos/dual_role.mp4"><img src="../docs/cases/dual_role/thumb.jpg" alt="Video hỗn hợp" width="18%"></a>
<a href="../docs/cases/videos/salted_egg.mp4"><img src="../docs/cases/salted_egg/thumb.jpg" alt="Video giải thích 3D" width="18%"></a>
<a href="../docs/cases/videos/v10_oiioii_gen_coding_first.mp4"><img src="../docs/cases/v10/thumb.jpg" alt="Video quảng bá sản phẩm" width="18%"></a>
<a href="../docs/cases/videos/qing_mv.mp4"><img src="../docs/cases/qing_mv/thumb.jpg" alt="Video âm nhạc" width="18%"></a>
<a href="../docs/cases/videos/unboxing.mp4"><img src="../docs/cases/unboxing/thumb.jpg" alt="Mở hộp" width="18%"></a>
</p>

## Kết quả remake

Các ví dụ so sánh này được tạo riêng để minh họa cách thay đổi chủ thể hoặc bối cảnh.

Dưới đây là 3 bài remake mà OiiOii từng giới thiệu trong các bài viết WeChat. Chúng tôi làm 2 phiên bản cho mỗi bài: một bản thay đúng thành phần như OiiOii, và một bản thay luôn cả chủ thể, bối cảnh lẫn đạo cụ.
Mỗi ảnh GIF phát đồng bộ 4 phiên bản: bản gốc, bản remake của OiiOii, bản remake của chúng tôi và bản thay đổi thành phần.

<table>
<tr><td>
<b>Thay trang phục góc quay từ trên xuống</b> · 12 giây<br>
Thay tương đương: nữ → nam, 3 bộ đồ → trang phục nam tương ứng. Thay thành phần: cô gái mặc 3 bộ Hán phục cổ trang trong thư phòng Trung Hoa; điều khiển từ xa biến thành quạt tròn.<br>
<img src="../docs/cases/remake/outfit.gif"><br>
<a href="../docs/cases/remake/outfit_compare.mp4">Video đối chiếu HD (có âm thanh)</a> · <a href="../docs/cases/remake/outfit_sheet.jpg">ảnh cắt cùng thời điểm</a>
</td></tr>
<tr><td>
<b>Hoạt hình cắt giấy / màu nước</b> · 30 giây<br>
Thay tương đương: cô bé đất sét mới làm nhân vật chính. Thay thành phần: một chú cáo; rừng → rạn san hô, mây → bầu trời sao, hoàng hôn → cực quang.<br>
<img src="../docs/cases/remake/paper.gif"><br>
<a href="../docs/cases/remake/paper_compare.mp4">Video đối chiếu HD (có âm thanh)</a> · <a href="../docs/cases/remake/paper_sheet.jpg">ảnh cắt cùng thời điểm</a>
</td></tr>
<tr><td>
<b>Video sản phẩm cầm tay</b> · 21 giây · 11 shot<br>
Thay tương đương: một sản phẩm mới hoàn toàn, nhãn dán tiếng Anh → chú thích tiếng Trung. Thay thành phần: sản phẩm màu hồng, nhà bếp → bàn cắm trại, nguyên liệu mới.<br>
<img src="../docs/cases/remake/juicer.gif"><br>
<a href="../docs/cases/remake/juicer_compare.mp4">Video đối chiếu HD (có âm thanh)</a> · <a href="../docs/cases/remake/juicer_sheet.jpg">ảnh cắt cùng thời điểm</a>
</td></tr>
</table>

Các video đối chiếu HD sử dụng âm thanh gốc. Bản gốc và các bản của OiiOii được trích từ bài viết để tiện đối chiếu.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=xiaokaikiss-cmd/senlin-video&type=Date)](https://star-history.com/#xiaokaikiss-cmd/senlin-video&Date)

## Câu hỏi thường gặp

<details>
<summary>Tôi có thể lấy video của người khác rồi đăng lại nguyên bản không?</summary>

Không. senlin-video sinh ra để bạn học hỏi cấu trúc, nhịp dựng và kỹ thuật của một video, sau đó tự làm lại bằng tư liệu mà bạn có bản quyền. Đừng tái sử dụng cảnh quay, âm nhạc, nhân vật hay hình ảnh cá nhân của người khác. Khi xuất bản, hãy tuân thủ quy định của nền tảng và yêu cầu gắn nhãn nội dung AI tại địa phương.

</details>

## Tài liệu

[VIDEO.md](../docs/en/videomd.md) · [CLI](../docs/en/cli.md)

## Cộng đồng

Đặt câu hỏi, trao đổi case phân tích và ý tưởng remake tại [GitHub Issues](https://github.com/xiaokaikiss-cmd/senlin-video/issues).

## Ghi nhận

Lấy cảm hứng từ [REA (Reverse Engineer Anything)](https://github.com/morluto/rea): đi ngược từ những gì quan sát được để truy ra cách chế tác, mọi kết luận đều có bằng chứng đi kèm và được kiểm chứng bằng đo đạc.

[Apache-2.0](../LICENSE) · [NOTICE](../NOTICE)
