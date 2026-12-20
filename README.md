# Kiều Tuấn Dũng · Academic profile / Hồ sơ học thuật

Website cá nhân tại https://ktzung.github.io/, xuất bản bằng GitHub Pages từ nhánh `main`, thư mục gốc. Website có hai phiên bản tĩnh hoàn chỉnh, không cần dịch tự động trong trình duyệt.

## Trang công khai

| Nội dung | Tiếng Việt | English |
| --- | --- | --- |
| Hồ sơ, nghiên cứu, công bố, đề tài, đào tạo, giảng dạy, liên hệ | `/` | `/en/` |
| Danh mục 47 học liệu | `/hoc-lieu.html` | `/en/resources.html` |
| Danh mục công bố tải về | `/assets/danh-sach-cong-bo.txt` | `/assets/publications.en.txt` |

Nút VI/EN hiện trên cả bốn trang. Chuyển ngôn ngữ giữ loại trang, mục đang xem, từ khoá tìm kiếm, năm công bố và nhóm học liệu. Tìm kiếm dùng cùng chỉ mục Việt/Anh nên giữ được kết quả khi đổi ngôn ngữ. Khi tắt JavaScript, các liên kết ngôn ngữ vẫn hoạt động và nội dung vẫn có đầy đủ; phần lưu ngữ cảnh/bộ lọc cần JavaScript.

## Nguồn nội dung dùng chung

- `data/profile.json`: nguồn gốc tiếng Việt, các ID, URL, tác giả, năm và các dữ kiện chung. Gồm 16 công trình, 5 đề tài, 4 mục đào tạo, 2 mục công tác, 5 chủ đề giảng dạy, 3 hướng nghiên cứu và 47 học liệu.
- `data/profile.en.json`: bản dịch theo cùng ID. Tác giả, năm, URL, danh mục và ảnh minh hoạ được kế thừa từ nguồn chung; không sao chép sang bộ dữ liệu độc lập.
- `data/interface.json`: nhãn giao diện, trạng thái, hướng dẫn và metadata Việt/Anh.
- `scripts/build_site.py`: sinh bốn trang, hai TXT và sitemap. Build dừng khi thiếu ID/bản dịch hoặc khi nguồn tiếng Việt đã đổi nhưng phiên bản bản dịch chưa được rà lại.

`_source_hashes` trong bản dịch lưu SHA256 các trường gốc đã được rà soát. Khi đổi nội dung tiếng Việt, cần cập nhật bản dịch tương ứng và dấu vết nguồn sau khi kiểm tra ý nghĩa. Không tự làm mới hash để bỏ qua bước dịch. Các trường chung như URL/tác giả/năm không cần dịch; thay đổi của chúng đi vào cả hai phiên bản khi build.

Với công trình tiếng Việt, bản tiếng Anh dùng tên/nơi công bố đã dịch để tra cứu và giữ thông tin thư mục gốc trong mục “Original bibliographic entry”. Tên tác giả, tên gốc, năm và thông tin ISBN/ISSN được giữ; không bổ sung DOI, h-index hoặc xếp hạng chưa được cung cấp. Danh mục song ngữ không có nghĩa là 47 website học liệu liên kết đã được dịch; mỗi website đích giữ ngôn ngữ riêng, được nêu rõ ngay trên danh mục.

## Đồ hoạ và giao diện

`assets/graphics/` chứa 15 SVG gốc sinh bằng `scripts/build_graphics.py`: nghiên cứu học liên kết, thị giác máy tính, tính toán phân tán, các đề tài và nhóm học liệu. Các hình là minh hoạ khái niệm/chủ đề, không biểu diễn số liệu hay kết quả thực nghiệm. Hình được hiển thị đầy đủ, không cắt mất trục/nút/liên kết. Ảnh cá nhân hiện có giữ nguyên tệp; bố cục dùng CSS.

Phông Be Vietnam Pro được lưu cục bộ với giấy phép SIL OFL tại `assets/fonts/OFL.txt`. Không có framework, dịch vụ AI, script hay phông chữ tải từ CDN khi chạy.

## Sinh và kiểm tra

```sh
python3 scripts/build_graphics.py  # chỉ cần khi sửa minh hoạ
python3 scripts/build_site.py
python3 scripts/qa_content.py
python3 scripts/qa_bilingual.py
node --check site.js
python3 -m http.server 8794 --bind 127.0.0.1
```

Mở http://127.0.0.1:8794/. Kiểm tra cả hai trang của mỗi ngôn ngữ, nút VI/EN ở màn hình nhỏ, bàn phím, tìm kiếm, bộ lọc, trạng thái rỗng và chuyển ngôn ngữ trong lúc đang lọc. Bằng chứng chạy thử nằm trong `.build/` (không xuất bản). Lượt kiểm tra địa phương có 252 kiểm tra nội dung cũ và 495 kiểm tra song ngữ/tài nguyên; kiểm tra trình duyệt bao phủ bốn trang ở sáu kích thước, gồm điện thoại nhỏ và nằm ngang. Những kiểm tra này không chứng nhận toàn bộ nội dung học thuật hoặc tình trạng hoạt động của các website đích.

Nút in hồ sơ dùng hộp thoại in/lưu PDF của trình duyệt; không phải CV PDF được biên soạn riêng. `beforeprint` mở toàn bộ công trình và thông tin gốc, kể cả khi đang lọc; sau in khôi phục trạng thái.

## Lưu trữ và triển khai

- `archive/2026-12-20/`: giao diện gốc trước lần nâng cấp học thuật, giữ nguyên bốn tệp theo `data/archive-2026-12-20.json`.
- `archive/academic-v1-2026-12-20.zip`: ảnh chụp nguồn đầy đủ của bản học thuật trước khi thêm song ngữ; commit và SHA256 tại `data/archive-academic-v1.json`.
- `docs/deployment.md`: nền tảng và quy trình xuất bản.
- `docs/bilingual-design.md`: cấu trúc ngôn ngữ, thiết kế và phạm vi kiểm tra.

Commit/push các tệp tĩnh đã kiểm tra lên `origin/main`; đợi Pages build đúng commit và kiểm tra bốn URL công khai. Khôi phục bằng commit đảo thay đổi, không ghi đè lịch sử hoặc xoá bản lưu.
