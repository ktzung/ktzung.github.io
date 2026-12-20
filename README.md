# Kiều Tuấn Dũng · Hồ sơ học thuật

Website cá nhân tại https://ktzung.github.io/, xuất bản bằng GitHub Pages từ nhánh `main`, thư mục gốc.

## Cấu trúc

- `index.html`: hồ sơ, hướng nghiên cứu, công bố, đề tài, quá trình công tác/đào tạo, giảng dạy và liên hệ.
- `hoc-lieu.html`: danh mục đầy đủ 47 tài nguyên, có tìm kiếm không dấu và lọc theo nhóm.
- `data/profile.json`: dữ liệu nội dung kế thừa từ hồ sơ trước nâng cấp. Cập nhật thông tin và công trình tại đây rồi sinh lại hai trang.
- `styles.css`, `site.js`: giao diện và tương tác dùng chung; không framework, không gọi API bên ngoài.
- `assets/danh-sach-cong-bo.txt`: danh mục công trình tải về, sinh từ dữ liệu hiện có. Không tự bổ sung DOI hoặc tác giả còn thiếu.
- `archive/2026-12-20/`: bản giao diện trước nâng cấp, giữ nguyên byte của HTML, CSS và ảnh. `data/archive-2026-12-20.json` lưu mã commit và SHA256 để kiểm tra bảo toàn.

## Cập nhật

```sh
python3 scripts/build_site.py
python3 scripts/qa_content.py
node --check site.js
python3 -m http.server 8794 --bind 127.0.0.1
```

Mở http://127.0.0.1:8794/ để kiểm tra. Các trang tĩnh giữ đầy đủ nội dung khi tắt JavaScript; bật JavaScript để dùng tìm kiếm, menu thu gọn và in hồ sơ. CSS bản in và sự kiện `beforeprint` mở toàn bộ danh mục công trình, kể cả khi đang lọc; sau khi in, các trạng thái được khôi phục. Nút lưu PDF dùng hộp thoại in của trình duyệt, không phải một CV PDF đã được biên soạn riêng.

Phông Be Vietnam Pro được lưu cục bộ với giấy phép SIL OFL trong `assets/fonts/OFL.txt`. Ảnh hiện có được giữ nguyên; vùng hiển thị được bố trí bằng CSS.

## Nội dung học thuật

Bản nâng cấp giao diện giữ 16 công trình, 5 đề tài, quá trình đào tạo/công tác và toàn bộ 55 liên kết bên ngoài trong hồ sơ gốc. Danh mục học liệu gồm 19 tài nguyên có mô tả và 28 liên kết phòng thực hành. Các nhãn quảng bá/xếp hạng không xuất hiện trong giao diện mới. Không suy đoán DOI, số trích dẫn, h-index, thứ hạng tạp chí hoặc thông tin hồ sơ chưa được cung cấp. Dữ liệu thư mục kế thừa chưa thay thế việc đối chiếu metadata với nhà xuất bản.

## Kiểm tra và xuất bản

Kiểm tra nội dung bảo toàn, liên kết/tệp cục bộ và SHA256 bản lưu bằng `scripts/qa_content.py`. Bằng chứng chạy thử nằm trong `.build/` (không xuất bản). Kiểm tra tương tác trên trang hồ sơ và danh mục ở 375/768/1024/1440px, menu điện thoại, tìm kiếm không dấu, lọc năm/nhóm, trạng thái không có kết quả, đặt lại và lỗi JavaScript. Không coi việc giữ liên kết bên ngoài là xác nhận nội dung hay tình trạng hoạt động của tất cả website đích.

Commit và push các tệp tĩnh đã kiểm tra lên `origin/main`. Theo dõi GitHub Pages đến khi build `built` đúng commit và kiểm tra bản công khai. Khôi phục bằng commit đảo thay đổi; không ghi đè lịch sử.
