# Kiều Tuấn Dũng · Academic profile / Hồ sơ học thuật

Website cá nhân tại https://ktzung.github.io/, xuất bản bằng GitHub Pages từ nhánh `main`, thư mục gốc. Website có hai phiên bản tĩnh hoàn chỉnh, không cần dịch tự động trong trình duyệt.

## Trang công khai

| Nội dung | Tiếng Việt | English |
| --- | --- | --- |
| Hồ sơ, nghiên cứu, công bố, đề tài, đào tạo, giảng dạy, liên hệ | `/` | `/en/` |
| Danh mục 47 học liệu | `/hoc-lieu.html` | `/en/resources.html` |
| Danh mục công bố tải về | `/assets/danh-sach-cong-bo.txt` | `/assets/publications.en.txt` |
| CV khoa học, xem từng trang và tải Word/PDF | `/#cv` | `/en/#cv` |

Nút VI/EN hiện trên cả bốn trang. Chuyển ngôn ngữ giữ loại trang, mục đang xem, từ khoá tìm kiếm, năm công bố và nhóm học liệu. Tìm kiếm dùng cùng chỉ mục Việt/Anh nên giữ được kết quả khi đổi ngôn ngữ. Khi tắt JavaScript, các liên kết ngôn ngữ vẫn hoạt động và nội dung vẫn có đầy đủ; phần lưu ngữ cảnh/bộ lọc cần JavaScript.

## Nguồn nội dung dùng chung

- `data/profile.json`: nguồn gốc tiếng Việt, các ID, URL, tác giả, năm và các dữ kiện chung. Gồm 16 công trình, 5 đề tài, 4 mục đào tạo, 2 mục công tác, 5 chủ đề giảng dạy, 3 hướng nghiên cứu và 47 học liệu.
- `data/profile.en.json`: bản dịch theo cùng ID. Tác giả, năm, URL, danh mục và ảnh minh hoạ được kế thừa từ nguồn chung; không sao chép sang bộ dữ liệu độc lập.
- `data/interface.json`: nhãn giao diện, trạng thái, hướng dẫn và metadata Việt/Anh.
- `scripts/build_site.py`: sinh bốn trang, hai TXT và sitemap. Build dừng khi thiếu ID/bản dịch hoặc khi nguồn tiếng Việt đã đổi nhưng phiên bản bản dịch chưa được rà lại.

`_source_hashes` trong bản dịch lưu SHA256 các trường gốc đã được rà soát. Khi đổi nội dung tiếng Việt, cần cập nhật bản dịch tương ứng và dấu vết nguồn sau khi kiểm tra ý nghĩa. Không tự làm mới hash để bỏ qua bước dịch. Các trường chung như URL/tác giả/năm không cần dịch; thay đổi của chúng đi vào cả hai phiên bản khi build.

Tên bài và nơi công bố là dữ liệu thư mục, không được tự dịch. Bản tiếng Anh dùng tên gốc của 5 bài tiếng Anh, thêm đúng 2 tên tiếng Anh in trong tóm tắt của nhà xuất bản cho bài tiếng Việt; 9 tên còn lại được giữ bằng tiếng Việt. Sáu DOI, tác giả, tập/số/trang được đối chiếu Crossref và nguồn gốc; riêng FedDC dùng năm số tạp chí 2025, ghi riêng ngày trực tuyến 2024-12-02. `data/publication-verification.json` lưu quyết định từng mục, `data/publication-sources.json` giữ các trường metadata thực đã lấy từ Crossref. Đợt verified-v3 xác nhận thêm ba PDF gốc TLU (Moodle 2019, IoT 2018, chia sẻ tài nguyên 2018), bổ sung đủ tác giả, trang và ISBN. Hai mục HNUE vẫn chờ nguồn sơ cấp: bài Mesh có metadata chép từ bản sao, được gắn nhãn nguồn thứ cấp; bài Workflow 2013 có bản ghi hội thảo gần tên năm 2012 chưa thể gộp. Một mục khác có biến thể chính tả ở mục lục được ghi rõ. Không suy đoán DOI hoặc xếp hạng. Danh mục song ngữ không có nghĩa là 47 website học liệu liên kết đã được dịch; mỗi website đích giữ ngôn ngữ riêng, được nêu rõ ngay trên danh mục.

## Đồ hoạ và giao diện

`assets/graphics/` chứa 15 SVG gốc sinh bằng `scripts/build_graphics.py`: nghiên cứu học liên kết, thị giác máy tính, tính toán phân tán, các đề tài và nhóm học liệu. Các hình là minh hoạ khái niệm/chủ đề, không biểu diễn số liệu hay kết quả thực nghiệm. Hình được hiển thị đầy đủ, không cắt mất trục/nút/liên kết. Ảnh cá nhân hiện có giữ nguyên tệp; bố cục dùng CSS.

Phông Be Vietnam Pro được lưu cục bộ với giấy phép SIL OFL tại `assets/fonts/OFL.txt`. Không có framework, dịch vụ AI, script hay phông chữ tải từ CDN khi chạy.

## Sinh và kiểm tra

```sh
python3 scripts/build_graphics.py  # chỉ cần khi sửa minh hoạ
python3 scripts/build_site.py
python3 scripts/qa_content.py
python3 scripts/qa_bilingual.py
python3 scripts/qa_cv.py
python3 scripts/qa_publication_sources.py
node --check site.js
python3 -m http.server 8794 --bind 127.0.0.1
```

Mở http://127.0.0.1:8794/. Kiểm tra cả hai trang của mỗi ngôn ngữ, nút VI/EN ở màn hình nhỏ, bàn phím, tìm kiếm, bộ lọc, trạng thái rỗng và chuyển ngôn ngữ trong lúc đang lọc. Bằng chứng chạy thử nằm trong `.build/` (không xuất bản). Đợt verified-v3 đạt 321 kiểm tra nội dung/liên kết/bản lưu, 734 kiểm tra song ngữ/tài nguyên, 663 kiểm tra CV và 241 kiểm tra nguồn công bố. Đã xem trực quan đủ 14 trang CV cuối và chạy 20 kiểm tra trình duyệt, gồm 4 cấu hình Việt/Anh ở 375 và 1280 px, ghi ở `docs/academic-cv.md`. Những kiểm tra này không chứng nhận toàn bộ nội dung học thuật hoặc tình trạng hoạt động của các website đích.

CV khoa học có hai bản Việt/Anh, mỗi bản 7 trang A4, với Word có thể chỉnh sửa và PDF xuất từ chính bản Word. Mục `#cv` có bốn liên kết tải trực tiếp, ảnh trang đầu và khung xem trước chuyển từng trang; không phụ thuộc trình đọc PDF nhúng hoặc dịch vụ bên ngoài. Xem trước thu gọn khi vào hồ sơ, mở qua liên kết trên từng thẻ; liên kết sâu `#cv-preview-vi` và `#cv-preview-en` mở đúng bản. Nút VI/EN giữ mục CV đang xem. Khi tắt JavaScript, các nút tải, liên kết PDF và toàn bộ ảnh trang trong mục mở rộng vẫn sử dụng được.

CV kế thừa dữ liệu đã kiểm tra của website: đủ 16 công trình, 5 đề tài, 4 mục đào tạo, 2 mục công tác, 3 hướng nghiên cứu, 5 chủ đề giảng dạy và 19 học liệu tiêu biểu; dẫn tới danh mục đầy đủ 47 học liệu. Tên bài và nơi công bố theo bản gốc; tên tiếng Anh bổ sung chỉ dùng khi nhà xuất bản đã in trong bài. Các liên kết DOI/bản ghi nguồn được giữ trong Word và PDF. Phiên bản đã đối chiếu đặt tại `assets/cv/2026-12-20/verified-v3/`; các tệp 6 trang trước đó giữ nguyên liên kết và byte dữ liệu, hai bản lưu toàn bộ tại `archive/academic-cv-v1-2026-12-20.zip` và `archive/academic-cv-v2-2026-12-20.zip`. Bản verified-v2 và mọi liên kết tải cũ được giữ nguyên byte dữ liệu. Không tự điền danh sách tác giả còn thiếu, bằng cấp hoặc chỉ số trích dẫn. Quy trình tái tạo và kiểm tra ở `docs/academic-cv.md`.

Nút in hồ sơ cũ vẫn dùng hộp thoại in của trình duyệt. `beforeprint` mở toàn bộ công trình và thông tin gốc, kể cả khi đang lọc; sau in khôi phục trạng thái. Phần CV tải về được loại khỏi bản in trang web để tránh lặp các trang xem trước.

## Lưu trữ và triển khai

- `archive/2026-12-20/`: giao diện gốc trước lần nâng cấp học thuật, giữ nguyên bốn tệp theo `data/archive-2026-12-20.json`.
- `archive/academic-v1-2026-12-20.zip`: ảnh chụp nguồn đầy đủ của bản học thuật trước khi thêm song ngữ; commit và SHA256 tại `data/archive-academic-v1.json`.
- `docs/deployment.md`: nền tảng và quy trình xuất bản.
- `docs/bilingual-design.md`: cấu trúc ngôn ngữ, thiết kế và phạm vi kiểm tra.

Commit/push các tệp tĩnh đã kiểm tra lên `origin/main`; đợi Pages build đúng commit và kiểm tra bốn URL công khai. Khôi phục bằng commit đảo thay đổi, không ghi đè lịch sử hoặc xoá bản lưu.
