# Kiểm thử hệ thống

Tài liệu này ghi các ca kiểm thử chức năng và số đo thời gian xử lý của hệ thống phân tích đánh giá sản phẩm (Streamlit + SQLite, mô hình PhoBERT ABSA và BERTopic). Nội dung dùng cho mục "Kiểm thử" của Chương 3 trong báo cáo.

## 1. Môi trường và cách kiểm thử

| Mục | Giá trị |
|---|---|
| Ngày chạy | 08/12/2026 (nhóm TC – Trang chủ: 09/12/2026) |
| Máy | Laptop Intel Core i5-11400H (6 nhân, 12 luồng, 2,7 GHz), RAM 16 GB, Windows 11; **chỉ dùng CPU** |
| Phần mềm | Python 3.12.10, Streamlit 1.68.0, torch 2.15.0 (CPU), transformers 5.26.0, bertopic 0.17.4, underthesea 9.5.0 |
| Mô hình | PhoBERT ABSA `phobert-absa-20261207-ep9`, BERTopic K = 10 (`bertopic-k10`) |
| Dữ liệu trong CSDL | 3.522 review điện thoại mẫu (Thế Giới Di Động), 82 sản phẩm, 5.887 lượt nhắc khía cạnh |

Các ca kiểm thử chạy tự động bằng script trong thư mục `tests/`. Giao diện được kiểm thử bằng **Streamlit AppTest**: script mở trang, điền ô nhập, tải file, bấm nút, chọn bộ lọc như người dùng, rồi đọc lại các phần tử hiển thị (thông báo, chỉ số, bảng, biểu đồ) và ngoại lệ nếu có.

| Script | Phạm vi |
|---|---|
| `tests/test_quick_page.py` | Trang Phân tích nhanh, Trang chủ |
| `tests/test_home_page.py` | Trang chủ: không nạp mô hình, chỉ số, ví dụ kết quả, liên kết tới các trang |
| `tests/test_upload_utils.py` | Đọc file tải lên, đoán cột, đọc số sao |
| `tests/test_pages.py` | Trang Tải dữ liệu (mô hình thật) → Dashboard (bộ lọc) → xóa bộ dữ liệu |
| `tests/test_upload_save.py` | Trang Tải dữ liệu: file lớn, chọn trùng cột, đặt tên, ghi đè; trang So sánh với dữ liệu tải lên (mô hình giả MOCK) |
| `tests/test_compare_page.py` | Trang So sánh, kiểm tra lại Dashboard |
| `tests/test_db.py` | Lớp CSDL `src/db.py` trên một file CSDL tạm |
| `tests/verify_inference.py` | Mô hình trên máy cá nhân so với kết quả chạy trên Kaggle; các ca biên của bộ suy luận |
| `src/inference.py --benchmark` | Đo thời gian xử lý |

Một ca **Đạt** khi hệ thống không phát sinh lỗi ngoài ý muốn và phản hồi đúng như cột "Kết quả mong đợi". Ca nào đạt về chức năng nhưng cho thấy hạn chế của mô hình thì ghi chú ở mục 4.

## 2. Ca kiểm thử chức năng

### 2.1. Phân tích nhanh một review

| Mã | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| PT-01 | Review có cả khen lẫn chê: "Pin trâu, dùng cả ngày không hết, nhưng camera chụp đêm hơi mờ. Giá hơi cao so với cấu hình." | Thẻ khía cạnh có màu kèm chữ Khen/Chê, độ tin cậy, chủ đề kèm từ khóa | Camera: Chê (71%); Pin: Khen (74%); Giá: Khen (42%, ghi "chưa chắc"); chủ đề "Trải nghiệm máy: mượt, camera"; 104 ms | Đạt (Giá dự đoán sai, xem mục 4) |
| PT-02 | Ô nhập chỉ có khoảng trắng | Nhắc nhập nội dung, không gọi mô hình | "Hãy nhập nội dung review trước khi phân tích." | Đạt |
| PT-03 | Chỉ có emoji "😄😄😄" | Báo không còn chữ để phân tích | "Review không còn chữ nào sau khi bỏ emoji, ký hiệu và đường dẫn, nên không phân tích được." | Đạt |
| PT-04 | Review rất ngắn "ok" | Vẫn phân tích; câu quá ngắn không gán chủ đề | Tổng thể: Khen (98%); không gán chủ đề; 65 ms | Đạt |
| PT-05 | Câu không nhắc khía cạnh nào: "Mình mua hôm qua." | Thông báo "Không nhận ra khía cạnh cụ thể" | Hiện đúng thông báo; chủ đề "Bảo hành, đổi trả, hư hỏng"; 72 ms | Đạt (chủ đề chưa hợp lý, xem mục 4) |
| PT-06 | Review rất dài (522 token, vượt giới hạn 256 token) | Vẫn phân tích, báo rõ chỉ đọc 256 token đầu | Màn hình, Camera, Pin: Khen; ghi chú "Review dài (522 token), mô hình chỉ đọc 256 token đầu."; 527 ms | Đạt |
| PT-07 | Bấm nút ví dụ | Điền sẵn review mẫu vào ô nhập | Ô nhập có nội dung ví dụ | Đạt |
| PT-08 | Mở Trang chủ | Hiện 3 chỉ số lấy từ CSDL | 3.522 review; 82 sản phẩm; 5.887 lượt nhắc khía cạnh | Đạt |

### 2.2. Đọc file tải lên

| Mã | Đầu vào | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| TL-01 | CSV UTF-8, tên cột tiếng Việt ("Nội dung đánh giá", "Tên sản phẩm", "Hãng", "Số sao") | Đọc đúng, tự đoán 4 cột | Đọc 2 dòng × 6 cột, đoán đúng cả 4 cột | Đạt |
| TL-02 | CSV UTF-8 có BOM (lưu từ Excel) | Như TL-01 | Như TL-01 | Đạt |
| TL-03 | CSV bảng mã cp1258, phân cách `;`, tên cột không dấu | Tự nhận bảng mã và dấu phân cách | Đọc đúng; đoán đúng cột nội dung, sản phẩm, số sao | Đạt |
| TL-04 | CSV UTF-16, phân cách tab | Tự nhận bảng mã và dấu phân cách | Đọc đúng; đoán đúng cột nội dung, số sao | Đạt |
| TL-05 | File Excel `.xlsx`, tên cột tiếng Anh ("comment", "rating") | Đọc đúng, đoán cột | Đọc 2 dòng; đoán đúng cột nội dung, số sao | Đạt |
| TL-06 | File rỗng (0 byte) | Báo lỗi dễ hiểu | "File trống (0 byte)." | Đạt |
| TL-07 | File chỉ có khoảng trắng và dòng trống | Báo lỗi | "File trống, không có dữ liệu." | Đạt |
| TL-08 | File chỉ có dòng tiêu đề | Báo lỗi | "File không có dòng dữ liệu nào (chỉ có tiêu đề hoặc toàn ô trống)." | Đạt |
| TL-09 | File có tiêu đề, các dòng sau toàn ô trống | Báo lỗi | Như TL-08 | Đạt |
| TL-10 | File nhị phân bị đổi đuôi thành `.csv` | Báo lỗi, không đọc thành dữ liệu rác | "File không phải dạng văn bản CSV (có thể là file nhị phân bị đổi đuôi)." | Đạt |
| TL-11 | File văn bản bị đổi đuôi thành `.xlsx` | Báo lỗi | "Không đọc được file Excel (ValueError). File có thể bị hỏng hoặc không phải .xlsx thật." | Đạt |
| TL-12 | File `.pdf` | Từ chối định dạng | Ô tải file chỉ nhận `.csv`, `.txt`, `.xlsx`; hàm đọc file báo "Định dạng .pdf chưa được hỗ trợ." | Đạt |
| TL-13 | Cột số sao có nhiều kiểu ghi: "5", "4.0", "3 sao", "★★★☆☆", "10", "abc", trống, "0", "4,5" | Đọc được số sao hợp lệ; giá trị sai thì bỏ trống | 5, 4, 3, 3, trống, trống, trống, trống, 4 | Đạt ("4,5" làm tròn thành 4, xem mục 4) |
| TL-14 | CSV không có dòng tiêu đề | Ghi rõ yêu cầu dòng đầu là tên cột | Dòng đầu bị coi là tên cột; ô tải file có hướng dẫn "Dòng đầu là tên cột" | Đạt (hạn chế, xem mục 4) |

### 2.3. Phân tích hàng loạt và lưu kết quả

| Mã | Đầu vào / thao tác | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| HL-01 | File `.xlsx` gồm 30 review thật, 2 dòng trống, 1 review chỉ có emoji, số sao sai ("9", "abc"), thiếu hãng | Bỏ dòng trống, phân tích phần còn lại, báo số sao không hợp lệ | "Sẽ phân tích 31 review (bỏ 2 dòng trống ở cột nội dung)"; bảng kết quả có cột tóm tắt, 10 cột khía cạnh, cột chủ đề | Đạt |
| HL-02 | File 5.010 dòng | Cảnh báo và chỉ phân tích 5.000 dòng đầu | "File có 5.010 review, mỗi lần chỉ phân tích 5.000 dòng đầu."; ước tính khoảng 8 phút trên CPU | Đạt |
| HL-03 | Chọn cùng một cột cho hai vai trò (nội dung và sản phẩm) | Cảnh báo | "Một cột đang được chọn cho nhiều vai trò, hãy kiểm tra lại." | Đạt |
| HL-04 | Lưu với tên trống | Báo lỗi | "Hãy đặt tên cho bộ dữ liệu." | Đạt |
| HL-05 | Lưu với tên trùng bộ dữ liệu mẫu `tgdd_mau` | Báo lỗi | "Tên này dành cho dữ liệu mẫu, hãy chọn tên khác." | Đạt |
| HL-06 | Lưu với tên mới | Lưu thành công, Dashboard mở sẵn bộ này | "Đã lưu 5 review vào …" | Đạt |
| HL-07 | Lưu lại cùng tên, không đánh dấu "Ghi đè" | Báo lỗi tên đã tồn tại | "Tên đã tồn tại. Đánh dấu “Ghi đè” hoặc đặt tên khác." | Đạt |
| HL-08 | Lưu lại cùng tên, có đánh dấu "Ghi đè" | Thay dữ liệu cũ, không nhân đôi | Lưu thành công; bộ dữ liệu vẫn có 5 review (không thành 10) | Đạt |
| HL-09 | Xóa bộ dữ liệu đã tải lên | Xóa review, dự đoán và sản phẩm không còn review | Bộ thử bị xóa, CSDL chỉ còn 3.522 review mẫu | Đạt |

### 2.4. Dashboard

| Mã | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| DB-01 | Mở Dashboard với dữ liệu mẫu | 4 chỉ số, biểu đồ khía cạnh, số sao, chủ đề, "Vấn đề cần chú ý", review theo khía cạnh | Đủ 5 mục, không lỗi | Đạt |
| DB-02 | Lọc hãng Apple | Chỉ số và biểu đồ cập nhật theo bộ lọc | Cập nhật, không lỗi | Đạt |
| DB-03 | Apple, chỉ 1–2 sao | Như trên | 324 review; 1,4 sao trung bình; 96% review có lời chê; bị chê nhiều nhất: Dịch vụ & phụ kiện | Đạt |
| DB-04 | Thêm lọc một sản phẩm | Như trên | 62 review; 1,5 sao; 94% có lời chê | Đạt |
| DB-05 | Chuyển biểu đồ từ số lượt sang tỷ lệ | Trục và nhãn đổi sang % | Không lỗi | Đạt |
| DB-06 | Xem review khen về Pin | Danh sách review tiêu biểu đúng khía cạnh, cảm xúc | Không lỗi | Đạt |
| DB-07 | Chọn bộ dữ liệu vừa tải lên (HL-01) | Dashboard hiển thị theo bộ đó | 31 review; 2,8 sao; 68% có lời chê | Đạt |

### 2.5. So sánh hai sản phẩm

| Mã | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| SS-01 | Mở trang (mặc định 2 máy nhiều review nhất) | Thẻ tổng quan hai máy, câu tóm tắt, biểu đồ, bảng số liệu | iPhone 13 128GB (386 review, 3,8 sao, 49% có lời chê) và Xiaomi Redmi Note 13 (279 review, 3,1 sao, 70%); tóm tắt: iPhone 13 được khen nhiều hơn ở 6 khía cạnh, Redmi Note 13 hơn ở Màn hình (+22 điểm), 2 khía cạnh tương đương | Đạt |
| SS-02 | Chọn cùng một sản phẩm cho hai bên | Cảnh báo, không vẽ biểu đồ | "Hai bên đang là cùng một sản phẩm. Hãy chọn sản phẩm khác cho máy B." | Đạt |
| SS-03 | Lọc hãng Samsung cho máy B | Danh sách sản phẩm B chỉ còn Samsung, chọn sẵn máy nhiều review nhất | Galaxy S24 Ultra; so sánh cập nhật | Đạt |
| SS-04 | Đổi khía cạnh (Pin) và cảm xúc (Khen) ở phần review tiêu biểu | Review tiêu biểu mỗi bên đúng khía cạnh, cảm xúc | "46 lượt khen về pin (35% số lượt nhắc)" và "9 lượt khen về pin (29% số lượt nhắc)" | Đạt |
| SS-05 | Hai máy chỉ có 1–3 review | Không kết luận khi thiếu dữ liệu | "Không có khía cạnh nào được cả hai máy nhắc tới từ 5 lượt trở lên…"; liệt kê các khía cạnh ít dữ liệu | Đạt |
| SS-06 | Bộ dữ liệu tải lên có 2 sản phẩm, rất ít review | Trang chạy được, báo thiếu dữ liệu | Hai sản phẩm của file được chọn sẵn; báo chưa đủ dữ liệu để so sánh | Đạt |

### 2.6. Lớp cơ sở dữ liệu

| Mã | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| CS-01 | Tạo CSDL mới, nạp dữ liệu mẫu | 3.522 review, 82 sản phẩm, 5.887 dòng dự đoán | Đúng | Đạt |
| CS-02 | Lưu review tải lên không có cột hãng, có số sao sai (9) và một review trống | Lưu được; hãng và số sao sai để trống | Lưu 3 review; số sao "9" để trống | Đạt |
| CS-03 | Lưu review không có cột sản phẩm | Lưu được, không gắn sản phẩm | Lưu 1 review, sản phẩm trống | Đạt |
| CS-04 | Lọc theo hãng + số sao | Truy vấn đúng | Apple 1 sao: 182 review | Đạt |
| CS-05 | Xóa theo nguồn | Xóa review, dự đoán, sản phẩm không còn review | Xóa 6 review; sản phẩm về lại 82 | Đạt |

### 2.7. Mô hình và bộ suy luận

| Mã | Kiểm tra | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| MH-01 | PhoBERT chạy trên máy cá nhân so với kết quả chạy trên Kaggle (400 review điện thoại) | Khớp hoàn toàn | Khía cạnh và cảm xúc khớp 100% | Đạt |
| MH-02 | Chủ đề dự đoán lại so với chủ đề lúc huấn luyện BERTopic | Khớp phần lớn (UMAP `transform()` chỉ xấp xỉ) | Khớp 85,2%; review không gán chủ đề (-1) khớp 100% | Đạt (đặc điểm của UMAP) |
| MH-03 | Phân tích một review và phân tích hàng loạt cho cùng review | Kết quả giống nhau | Giống nhau | Đạt |
| MH-04 | Đầu vào `None`, NaN, chuỗi rỗng, chỉ emoji | Không lỗi; đánh dấu rỗng, không khía cạnh | Cả 4 được đánh dấu `is_empty`, "Không nhận ra khía cạnh cụ thể" | Đạt |
| MH-05 | Danh sách rỗng | Trả về bảng rỗng đúng cột | Bảng 0 dòng × 29 cột | Đạt |
| MH-06 | Review 562 token | Cắt ở 256 token, đánh dấu `truncated` | Đúng | Đạt |

### 2.8. Trang chủ

| Mã | Thao tác | Kết quả mong đợi | Kết quả thực tế | Đánh giá |
|---|---|---|---|---|
| TC-01 | Mở Trang chủ (mô hình thật; bộ suy luận bị thay bằng hàm báo lỗi để phát hiện nếu trang nạp mô hình) | Không lỗi, không nạp mô hình | Mở trong 0,6 giây; không gọi bộ suy luận | Đạt |
| TC-02 | Xem 3 chỉ số | Khớp CSDL | 3.522 review, 82 sản phẩm, 5.887 lượt nhắc khía cạnh | Đạt |
| TC-03 | Xem ví dụ kết quả (lưu sẵn) | Thẻ khía cạnh có màu kèm chữ Khen/Chê, có chủ đề | Camera – Chê; Pin, Hiệu năng, Dịch vụ & phụ kiện – Khen; chủ đề "Trải nghiệm máy: mượt, camera" | Đạt |
| TC-04 | Kiểm tra các liên kết | Liên kết trỏ tới trang có thật, đủ 4 trang | 8 liên kết, đủ Phân tích nhanh, Tải dữ liệu, Dashboard, So sánh | Đạt |
| TC-05 | Chuyển từ Trang chủ sang từng trang được liên kết (MOCK) | 4 trang mở không lỗi | Đúng | Đạt |
| TC-06 | Mở mục "Về mô hình" | Số liệu khớp `reports/results.md`, đủ 10 khía cạnh | Macro-F1 PhoBERT 0,643, SVM 0,620; đủ 10 khía cạnh | Đạt |
| TC-07 | Chế độ mô hình giả (MOCK) | Thanh bên cảnh báo mô hình giả | Đúng; khi chạy mô hình thật thì không có cảnh báo | Đạt |

**Tổng hợp:** 62 ca kiểm thử (Phân tích nhanh 8, đọc file 14, phân tích hàng loạt và lưu 9, Dashboard 7, So sánh 6, CSDL 5, mô hình 6, Trang chủ 7). Cả 62 ca đều đạt về chức năng; 5 ca có ghi chú về hạn chế (mục 4). Các ca HL-02 đến HL-08 và SS-06 chạy với mô hình giả (MOCK), vì chỉ kiểm tra luồng xử lý; HL-01 chạy với mô hình thật. TC-05 dùng MOCK để mở nhanh các trang.

## 3. Thời gian xử lý

Đo trên máy ở mục 1, chỉ dùng CPU. "Có chủ đề" là chạy cả PhoBERT (khía cạnh, cảm xúc) và BERTopic (chủ đề); "không chủ đề" chỉ chạy PhoBERT (tương ứng công tắc "Phân tích chủ đề" ở trang Tải dữ liệu).

| Việc | Thời gian | Cách đo |
|---|---|---|
| Nạp PhoBERT | 3,4–4,2 giây | `src/inference.py --benchmark` |
| Nạp PhoBERT + BERTopic (lần đầu mở trang Phân tích nhanh hoặc bấm Phân tích ở trang Tải dữ liệu) | 11,1 giây | `ReviewAnalyzer().warmup()`; sau đó mô hình được giữ trong bộ nhớ, không nạp lại |
| 1 review, có chủ đề | trung bình 146 ms (lớn nhất 465 ms) | `--benchmark`, 20 lần |
| 1 review, không chủ đề | trung bình 75 ms (lớn nhất 252 ms) | `--benchmark --no-topic`, 20 lần |
| 1.000 review, có chủ đề | 94,3 giây (94 ms/review) | `--benchmark --n 1000` |
| 1.000 review, không chủ đề | 39,0 giây (39 ms/review) | `--benchmark --n 1000 --no-topic` |
| 5.000 review (giới hạn một lần tải lên) | khoảng 7,9 phút có chủ đề; khoảng 3,3 phút không chủ đề | Ước tính từ số đo 1.000 review; trang Tải dữ liệu hiện ước tính "khoảng 8 phút" |
| Trang Phân tích nhanh: review thường (PT-01) | 104 ms | Thời gian trang hiển thị |
| Trang Phân tích nhanh: "ok" / chỉ emoji | 65 ms / 26 ms | Như trên |
| Trang Phân tích nhanh: review 522 token (PT-06) | 527 ms | Như trên |
| Trang Tải dữ liệu: 31 review (HL-01), có chủ đề | khoảng 5 giây | Chỉ số "Thời gian" trên trang (đo 08/12) |
| Dựng trang Dashboard (3.522 review, không lọc) | 1,6 giây lần đầu; 0,7–1,1 giây các lần sau | Streamlit AppTest, phía máy chủ, chưa tính thời gian trình duyệt vẽ biểu đồ |
| Dựng trang So sánh | 0,6–0,7 giây | Như trên |
| Tham chiếu: PhoBERT trên GPU Tesla T4 (Kaggle) | 3.522 review trong 1,8 giây | Notebook Kaggle |

Nhận xét:
- Một review được phân tích trong khoảng 0,1–0,15 giây, đủ nhanh để người dùng thấy kết quả gần như ngay lập tức. Review dài nhất (bị cắt ở 256 token) mất khoảng 0,5 giây.
- Phân tích hàng loạt trên CPU mất khoảng 1,5 phút cho 1.000 review. Tắt phân tích chủ đề nhanh hơn khoảng 2,4 lần. Với lượng review của một shop nhỏ (vài trăm đến vài nghìn review) thời gian này chấp nhận được. Khi triển khai thật cho nhiều người bán, nên chạy trên GPU: riêng phần PhoBERT, GPU T4 nhanh hơn CPU khoảng 75 lần (3.522 review trong 1,8 giây, tức khoảng 0,5 ms/review, so với 39 ms/review trên CPU).
- Dashboard và So sánh chỉ đọc kết quả đã lưu trong SQLite, không chạy mô hình, nên mở trong khoảng 1 giây.

## 4. Hạn chế phát hiện qua kiểm thử

Các ca dưới đây chạy đúng về chức năng nhưng cho thấy hạn chế của mô hình hoặc của cách nhập dữ liệu:

1. **Cảm xúc của khía cạnh Giá (PT-01).** "Giá hơi cao so với cấu hình" bị dự đoán là Giá: **Khen**, độ tin cậy 42%. Hệ thống đã ghi "chưa chắc" vì độ tin cậy dưới 60%, nên người dùng được cảnh báo. Lớp Trung tính và các cách chê nhẹ ("hơi cao") ít xuất hiện trong dữ liệu huấn luyện UIT-ViSFD.
2. **Chủ đề cho câu ngắn hoặc lệch nội dung.** "Mình mua hôm qua." được gán chủ đề "Bảo hành, đổi trả, hư hỏng" (PT-05). Review dài toàn lời khen về pin, màn hình, camera được gán chủ đề "Pin: nóng, tụt nhanh" (PT-06). BERTopic gán chủ đề theo từ ngữ chính ("pin") chứ không theo cảm xúc, nên tên chủ đề chỉ nên đọc như nhóm nội dung; khen hay chê do ABSA quyết định.
3. **Khía cạnh Lưu trữ (STORAGE)** gần như không được dự đoán (F1 phát hiện 0,069 trên tập test; 0 lượt trên 3.522 review mẫu), do tập huấn luyện chỉ có 132 câu nhắc khía cạnh này.
4. **File CSV không có dòng tiêu đề (TL-14)** sẽ mất dòng đầu vì bị coi là tên cột. Ô tải file đã ghi hướng dẫn.
5. **Số sao lẻ** như "4,5" được làm tròn thành 4 (TL-13), vì CSDL lưu số sao nguyên từ 1 đến 5.
6. **Chưa kiểm thử:** nhiều người dùng cùng lúc (tải đồng thời), hiển thị trên điện thoại. Giao diện trên trình duyệt được kiểm tra bằng mắt khi chụp ảnh màn hình.
