# Academic CV / CV khoa học

## Bản phát hành 2026-12-20

- Xem và tải: `https://ktzung.github.io/#cv`, `https://ktzung.github.io/en/#cv`.
- Bốn tài liệu tại `assets/cv/2026-12-20/`: `kieu-tuan-dung-academic-cv-{vi,en}.{docx,pdf}`.
- Mỗi ngôn ngữ 6 trang A4. PDF được xuất trực tiếp từ Word bằng LibreOffice đóng gói trong runtime Documents, không dùng thao tác in trang web để thay thế CV.
- Bộ chữ Times New Roman, đề mục xanh hải quân, mốc thời gian xanh ngọc, tiêu đề Word gốc, liên kết hoạt động và số trang bằng trường PAGE. Nội dung Word là văn bản chỉnh sửa được.
- 12 ảnh WebP xem trước được thu nhỏ từ chính ảnh render PDF cuối cùng; hai ảnh bìa dùng cho thẻ tải về. Ảnh tải chậm theo nhu cầu; JavaScript chỉ tăng cường điều khiển chuyển trang.

## Nguồn và phạm vi

`scripts/build_cv.py` dùng `Site` và các bản ghi đã kiểm tra tại `data/profile.json` và `data/profile.en.json`, cùng nhãn nhóm học liệu của `data/interface.json`. Không tạo bộ dữ liệu tiểu sử riêng. `data/cv.json` chỉ chọn ngày phát hành và các ID học liệu tiêu biểu.

Hai bản giữ đủ 16 công trình, 5 đề tài, toàn bộ đào tạo, công tác, nghiên cứu và giảng dạy trong hồ sơ hiện tại. 19 học liệu tiêu biểu được liên kết trực tiếp; danh mục 47 học liệu vẫn được giữ đầy đủ trên website. Các tên công trình và nơi công bố gốc được giữ trong cả hai CV; bản Anh thêm tên dịch tiếng Anh của công trình tiếng Việt. Một số công trình cũ chưa có danh sách tác giả trong nguồn nên CV giữ nguyên mức thông tin đã cung cấp. Không thêm chức danh, DOI, h-index, giải thưởng hoặc kinh nghiệm chưa có trong hồ sơ.

## Tái tạo

Cần Python với `python-docx`, `lxml`, `Pillow`, `pdfplumber`, `pypdf`; renderer Documents cần LibreOffice headless và Poppler. Trong môi trường Codex dùng các bản đóng gói cùng runtime, không dùng LibreOffice desktop. Biến `DOCX_RENDERER` trỏ đến `render_docx.py` của skill Documents.

```sh
python3 scripts/build_cv.py
python3 "$DOCX_RENDERER" assets/cv/2026-12-20/kieu-tuan-dung-academic-cv-vi.docx --output_dir .build/cv/vi-final --emit_pdf
python3 "$DOCX_RENDERER" assets/cv/2026-12-20/kieu-tuan-dung-academic-cv-en.docx --output_dir .build/cv/en-final --emit_pdf
# Rà tất cả các ảnh page-*.png của cả hai bản trước khi tiếp tục.
python3 scripts/finalize_cv.py
python3 scripts/build_site.py
python3 scripts/qa_cv.py
python3 scripts/qa_content.py
python3 scripts/qa_bilingual.py
node --check site.js
git diff --check
```

Nếu thêm bản phát hành, đổi `release` trong `data/cv.json` và đường dẫn render cho ngày tương ứng; giữ thư mục phát hành cũ để liên kết tải đã chia sẻ tiếp tục hoạt động. Các file ảnh thừa trong thư mục render cũ không được dùng: `finalize_cv.py` chỉ lấy đúng số trang của PDF vừa xuất. Không sửa trực tiếp các HTML sinh tự động.

`build_cv.py` ghi dấu vết nguồn và SHA256 Word vào `.build/cv/source-state.json`. `finalize_cv.py` từ chối nguồn/Word đã đổi hoặc PDF cũ hơn Word, sau đó ghi `data/cv-manifest.json` với số trang, dung lượng, danh sách ID và SHA256. Build website dừng khi các nguồn CV đã thay đổi mà chưa xuất lại. Không tự cập nhật dấu vết để bỏ qua bước biên soạn và render.

## Kiểm chứng phát hành

- Đã xem trực quan đủ 12 trang render cuối của hai tài liệu, kiểm tra dấu tiếng Việt, nội dung, khoảng cách, ngắt trang và chân trang.
- `qa_cv.py`: 604 kiểm tra nguồn chung, nội dung Word/PDF, đủ công trình và đề tài, bản dịch, trường PAGE, liên kết PDF/Word, 12 ảnh xem trước, các liên kết tải từ hai trang và cơ chế từ chối nguồn cũ.
- `qa_content.py`, `qa_bilingual.py`: giữ đầy đủ các học liệu, URL và bản lưu cũ; bộ kiểm tra hiểu fragment `#page=N` của PDF.
- Trình duyệt: 23 kiểm tra thao tác, không có lỗi console; mở cả hai khung xem trước, chuyển đủ sáu trang mỗi bản, kiểm tra trạng thái đầu/cuối, giữ mục khi đổi VI/EN; kiểm tra hai giao diện ở 320, 375, 768 và 1280 px. Bằng chứng chi tiết ở `.build/cv/`, không xuất bản.

Các kiểm tra này xác nhận sự nhất quán với dữ liệu hồ sơ được cung cấp, không thay thế việc thẩm định độc lập các công bố khoa học hoặc chứng nhận tình trạng hoạt động của tất cả website học liệu đích.
