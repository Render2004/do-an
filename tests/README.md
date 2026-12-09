# Script kiểm thử (viết 8/12/2026)

Chạy từ thư mục gốc dự án, đã kích hoạt `.venv`, đặt `$env:PYTHONIOENCODING="utf-8"`. Các script in kết quả ra màn hình (không dùng pytest).
Một số script dùng đường dẫn tuyệt đối `D:/do-an/...`; nếu chuyển máy thì sửa lại.

| Script | Kiểm tra gì | Lệnh |
|---|---|---|
| `test_upload_utils.py` | Đọc file tải lên: UTF-8/BOM/cp1258/UTF-16, `;` và tab, xlsx, file trống, chỉ tiêu đề, nhị phân, Excel giả, sai đuôi; đoán cột; đọc số sao | `python tests/test_upload_utils.py` |
| `test_db.py` | `src/db.py` trên DB tạm: lưu kết quả tải lên (thiếu hãng, sao sai), lọc, xóa theo nguồn | `python tests/test_db.py <đường_dẫn_db_tạm>` |
| `verify_inference.py` | `ReviewAnalyzer` khớp `predictions_absa.csv` (ABSA 100%) và `topics_bertopic.csv` (chủ đề ~85%), ca biên | `python tests/verify_inference.py` |
| `test_quick_page.py` | Trang Phân tích nhanh + Trang chủ bằng Streamlit AppTest: ví dụ, ô trống, emoji, "ok", không khía cạnh, review dài | `python tests/test_quick_page.py` |
| `test_pages.py` | Trang Tải dữ liệu (file lỗi, 30 review thật, lưu) → Dashboard (các bộ lọc) → xóa bộ thử `__test_upload__` | `python tests/test_pages.py` |
| `test_upload_save.py` | Trang Tải dữ liệu với mô hình giả (MOCK): file 5.010 dòng, chọn trùng cột, tên trống / trùng dữ liệu mẫu / trùng tên, ghi đè; trang So sánh với bộ tải lên. Ghi vào `data/app.db` rồi tự xóa bộ `__test_save__` | `python tests/test_upload_save.py` |
| `test_compare_page.py` | Trang So sánh bằng AppTest: mặc định 2 máy nhiều review nhất, chọn trùng máy, lọc hãng, đổi khía cạnh/cảm xúc, 2 máy ít review (ít dữ liệu); kiểm tra lại Dashboard | `python tests/test_compare_page.py` |
| `test_llm_zero_shot.py` | Cải tiến (a), **không gọi API**: đọc JSON của LLM (hợp lệ, bọc ```json```, thiếu khóa, nhãn lạ, hỏng), schema, prompt zero-shot, mẫu 200 câu cố định theo seed, đọc cache (bỏ cache khác phiên bản prompt), đọc lỗi 429; in "KẾT QUẢ: ĐẠT" | `python tests/test_llm_zero_shot.py` |
| `test_remote_assets.py` | Cải tiến (b), bản triển khai: tắt khi không đặt `REMOTE_ASSETS` (máy local), báo lỗi khi thiếu repo / repo thiếu file, tải giả. Thêm `--online`: chép code (không có `data/`, `models/`) ra thư mục tạm, tải thật từ repo riêng tư `Rustle04/do-an-demo-assets` (token `HF_TOKEN` trong `.env`), so mã băm với máy local, CSDL chỉ có dữ liệu mẫu, xóa bớt file rồi mở 5 trang bằng AppTest (common.py tự tải lại); in "KẾT QUẢ: ĐẠT" | `python tests/test_remote_assets.py` (thêm `--online`, khoảng 3 phút, cần mạng) |
| `test_home_page.py` | Cải tiến (c), Trang chủ bằng AppTest: không lỗi, **không nạp mô hình** (thay `ReviewAnalyzer` bằng hàm báo lỗi), 3 chỉ số khớp CSDL, ví dụ tĩnh có thẻ Khen/Chê, mọi `page_link` trỏ tới trang có thật và đủ 4 trang, mục Về mô hình; chế độ MOCK: cảnh báo ở thanh bên, chuyển sang từng trang không lỗi; in "KẾT QUẢ: ĐẠT" | `python tests/test_home_page.py` |
| `test_topic_nmf.py` | Cải tiến (d), NMF (`src/topic_nmf.py`), khoảng 10 giây, cần đã chạy `python src/topic_nmf.py --write`: cùng 8.823 review và cùng cách chấm với BERTopic/LDA (chấm lại BERTopic K = 10 khớp), NMF tất định, KL chạy được, review W toàn 0 không gán chủ đề, file đầu ra khớp mục `TOPIC_NMF`, các mục cũ của `results.md` không đổi so với `v1.0-core`, mô hình/file BERTopic, LDA không bị ghi đè; in "KẾT QUẢ: ĐẠT" | `python tests/test_topic_nmf.py` |
| `make_demo_upload.py` | Không phải kiểm thử: tạo `data/demo/review_shop_mau.xlsx` / `.csv` (210 review, 3 điện thoại, cột giống file người bán xuất ra) để tải lên khi demo, chụp ảnh | `python tests/make_demo_upload.py` |
| `render_charts.py` | Xuất biểu đồ Dashboard ra HTML để chụp bằng Chrome headless và xem bằng mắt | `python tests/render_charts.py <thư_mục_ra> light` (hoặc `dark`) |

Đo thời gian suy luận: `python src/inference.py --benchmark --n 1000` (và thêm `--no-topic`).

Kết quả lần chạy gần nhất (62 ca, đều đạt) và bảng thời gian xử lý: `reports/test_cases.md`.
