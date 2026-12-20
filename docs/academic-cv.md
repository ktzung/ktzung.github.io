# Academic CV / CV khoa học

## Bản đối chiếu nguồn 2026-12-20, verified-v3

- Xem và tải: `https://ktzung.github.io/#cv`, `https://ktzung.github.io/en/#cv`.
- Bốn tài liệu mới tại `assets/cv/2026-12-20/verified-v3/`: `kieu-tuan-dung-academic-cv-{vi,en}.{docx,pdf}`.
- Mỗi ngôn ngữ 7 trang A4. PDF được xuất trực tiếp từ Word bằng LibreOffice đóng gói trong runtime Documents, không dùng thao tác in trang web để thay thế CV.
- Bộ chữ Times New Roman, đề mục xanh hải quân, mốc thời gian xanh ngọc, tiêu đề Word gốc, liên kết hoạt động và số trang bằng trường PAGE. Nội dung Word là văn bản chỉnh sửa được.
- 14 ảnh WebP xem trước được thu nhỏ từ chính ảnh render PDF cuối cùng; hai ảnh bìa dùng cho thẻ tải về. Ảnh tải chậm theo nhu cầu; JavaScript chỉ tăng cường điều khiển chuyển trang.

## Nguồn và phạm vi

`scripts/build_cv.py` dùng `Site` và các bản ghi đã kiểm tra tại `data/profile.json` và `data/profile.en.json`, cùng nhãn nhóm học liệu của `data/interface.json`. Không tạo bộ dữ liệu tiểu sử riêng. `data/cv.json` chỉ chọn ngày phát hành và các ID học liệu tiêu biểu.

Hai bản giữ đủ 16 công trình, 5 đề tài, toàn bộ đào tạo, công tác, nghiên cứu và giảng dạy trong hồ sơ hiện tại. 19 học liệu tiêu biểu được liên kết trực tiếp; danh mục 47 học liệu vẫn được giữ đầy đủ trên website. Tên công trình và nơi công bố được giữ theo bản gốc. Bản Anh chỉ thêm tên tiếng Anh đã được nhà xuất bản in trong tóm tắt của hai bài tiếng Việt; các tên tự dịch trước đó đã bị loại bỏ. Liên kết DOI hoặc bản ghi nguồn được đính kèm vào các mục đã đối chiếu. Ba bài TLU 2018/2019 đã được đối chiếu trực tiếp PDF gốc, bổ sung tác giả, trang và ISBN. Hai mục HNUE còn chờ nguồn sơ cấp được đánh dấu rõ trên cả website, TXT và CV; một mục có biến thể chính tả ở mục lục được ghi trong hồ sơ đối chiếu. Sáu DOI được thêm từ nguồn xác nhận; không suy đoán DOI cho các mục khác. Bài Mesh dùng byline trên bản sao kèm nhãn nguồn thứ cấp; bài Workflow 2013 giữ trường tác giả trống vì bản ghi HNUE 2012 gần tên chưa xác định là cùng công trình. Không tự thêm chức danh, DOI, h-index, giải thưởng hoặc kinh nghiệm chưa có nguồn xác nhận. Chi tiết: `docs/publication-verification.md`.

## Tái tạo

Cần Python với `python-docx`, `lxml`, `Pillow`, `pdfplumber`, `pypdf`; renderer Documents cần LibreOffice headless và Poppler. Trong môi trường Codex dùng các bản đóng gói cùng runtime, không dùng LibreOffice desktop. Biến `DOCX_RENDERER` trỏ đến `render_docx.py` của skill Documents.

```sh
python3 scripts/build_cv.py
python3 "$DOCX_RENDERER" assets/cv/2026-12-20/verified-v3/kieu-tuan-dung-academic-cv-vi.docx --output_dir .build/cv/vi-final --emit_pdf
python3 "$DOCX_RENDERER" assets/cv/2026-12-20/verified-v3/kieu-tuan-dung-academic-cv-en.docx --output_dir .build/cv/en-final --emit_pdf
# Rà tất cả các ảnh page-*.png của cả hai bản trước khi tiếp tục.
python3 scripts/finalize_cv.py
python3 scripts/build_site.py
python3 scripts/qa_cv.py
python3 scripts/qa_publication_sources.py
python3 scripts/qa_content.py
python3 scripts/qa_bilingual.py
node --check site.js
git diff --check
```

Nếu thêm bản phát hành, đổi `release` và/hoặc `edition` trong `data/cv.json` cùng đường dẫn render tương ứng; giữ thư mục phát hành cũ để liên kết tải đã chia sẻ tiếp tục hoạt động. Các file ảnh thừa trong thư mục render cũ không được dùng: `finalize_cv.py` chỉ lấy đúng số trang của PDF vừa xuất. Không sửa trực tiếp các HTML sinh tự động.

`build_cv.py` theo dõi cả nhãn giao diện và mã dựng website dùng chung, rồi ghi dấu vết nguồn và SHA256 Word vào `.build/cv/source-state.json`. `finalize_cv.py` từ chối nguồn/Word đã đổi hoặc PDF cũ hơn Word, sau đó ghi `data/cv-manifest.json` với số trang, dung lượng, danh sách ID và SHA256. Build website dừng khi các nguồn CV đã thay đổi mà chưa xuất lại. Không tự cập nhật dấu vết để bỏ qua bước biên soạn và render.

## Kiểm chứng phát hành

- Đã xem trực quan đủ 14 trang render cuối của hai tài liệu, kiểm tra dấu tiếng Việt, nội dung, khoảng cách, ngắt trang và chân trang.
- `qa_cv.py`: 663 kiểm tra nguồn chung, nội dung Word/PDF, đủ công trình và đề tài, bản dịch, trường PAGE, liên kết PDF/Word, 14 ảnh xem trước, các liên kết tải từ hai trang và cơ chế từ chối nguồn cũ.
- `qa_content.py`, `qa_bilingual.py`: giữ đầy đủ các học liệu, URL và bản lưu cũ; bộ kiểm tra hiểu fragment `#page=N` của PDF.
- Đợt verified-v3: 20 kiểm tra trình duyệt, gồm 4 cấu hình Việt/Anh ở 375 và 1280 px; tìm theo tác giả mới, nhãn nguồn thứ cấp, giữ bộ lọc khi chuyển ngôn ngữ, mở/chuyển trang xem trước, liên kết tải bản mới và hai bản lưu. Không có lỗi console. Bằng chứng tại `.build/publication-audit-v3/`, không xuất bản.

Các kiểm tra này xác nhận sự nhất quán với dữ liệu hồ sơ được cung cấp, không thay thế việc thẩm định độc lập các công bố khoa học hoặc chứng nhận tình trạng hoạt động của tất cả website học liệu đích.

## Giữ bản trước

Bốn tệp đầu tiên tại `assets/cv/2026-12-20/` giữ nguyên byte dữ liệu. Bản ZIP toàn bộ website trước sửa metadata tại `archive/academic-cv-v1-2026-12-20.zip` được kiểm tra SHA256 và đối chiếu bốn tệp tải cũ. Toàn bộ bản verified-v2 được giữ nguyên và lưu thêm tại `archive/academic-cv-v2-2026-12-20.zip`. Bộ xem trước hiện tại dùng bảy trang của bản verified-v3; mọi liên kết tải cũ tiếp tục tồn tại. Bộ kiểm tra đối chiếu nguyên byte 20 tệp của bản verified-v2 với bản ZIP phát hành trước.
