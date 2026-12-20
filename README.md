# Phân tích chủ đề và cảm xúc theo khía cạnh từ đánh giá sản phẩm tiếng Việt

*Aspect-based topic and sentiment analysis for Vietnamese product reviews*

Đồ án tốt nghiệp ngành Khoa học dữ liệu và Trí tuệ nhân tạo, Khoa Khoa học máy tính, Trường Đại học Công nghệ Thông tin và Truyền thông Việt – Hàn (Đại học Đà Nẵng). Đồ án theo định hướng Khởi nghiệp và đổi mới sáng tạo, năm 2026.

## Mục lục

1. [Tổng quan](#1-tổng-quan)
2. [Bản demo trực tuyến](#2-bản-demo-trực-tuyến)
3. [Dữ liệu](#3-dữ-liệu)
4. [Mô hình và kết quả](#4-mô-hình-và-kết-quả)
5. [Hệ thống](#5-hệ-thống)
6. [Kiểm thử](#6-kiểm-thử)
7. [Cấu trúc thư mục](#7-cấu-trúc-thư-mục)
8. [Cài đặt và chạy](#8-cài-đặt-và-chạy)
9. [Hạn chế và hướng phát triển](#9-hạn-chế-và-hướng-phát-triển)
10. [Tài liệu tham khảo](#10-tài-liệu-tham-khảo)

## 1. Tổng quan

### Vấn đề

Người bán hàng trực tuyến nhận rất nhiều đánh giá của khách nhưng không có thời gian đọc hết. Số sao không cho biết khách đang khen hay chê điều gì. Ví dụ, một đánh giá 4 sao vẫn có thể chê pin. Những lời chê lặp lại vì thế dễ bị bỏ sót.

### Giải pháp

Hệ thống web nhận các đánh giá sản phẩm bằng tiếng Việt và cho biết:

- **Cảm xúc theo khía cạnh (ABSA):** đánh giá nhắc tới khía cạnh nào trong 10 khía cạnh (màn hình, camera, pin, hiệu năng, giá…), và khen, chê hay trung tính với từng khía cạnh.
- **Chủ đề:** đánh giá thuộc chủ đề nào (pin, tai nghe, bảo hành – đổi trả, nhân viên phục vụ…), kèm từ khóa.
- **Tổng hợp:** tỷ lệ khen/chê theo khía cạnh, theo hãng và theo sản phẩm; các vấn đề bị chê nhiều nhất kèm review tiêu biểu; so sánh hai sản phẩm.

Thay cho việc kết nối API của sàn thương mại điện tử, người bán xuất đánh giá từ trang quản lý shop ra file CSV hoặc Excel rồi tải lên hệ thống.

### Thành phần chính

| Thành phần | Công nghệ |
|---|---|
| Phân tích cảm xúc theo khía cạnh | PhoBERT fine-tune đa nhiệm (mô hình chính); TF-IDF + SVM (đối chứng) |
| Mô hình chủ đề | BERTopic, K = 10 (mô hình chính); LDA và NMF (đối chứng) |
| So sánh thêm | Gemini zero-shot (LLM) trên 200 câu thử |
| Tiền xử lý tiếng Việt | `underthesea` (tách từ), chuẩn hóa teencode |
| Giao diện | Streamlit, 5 trang, biểu đồ Plotly |
| Cơ sở dữ liệu | SQLite |
| Triển khai | Streamlit Community Cloud; mô hình lưu ở kho riêng tư trên Hugging Face |
| Huấn luyện PhoBERT | Kaggle (GPU Tesla T4) |

## 2. Bản demo trực tuyến

- Địa chỉ: https://review-absa-data.streamlit.app/
- Bản demo ở chế độ riêng tư: chỉ người được mời qua email mới xem được.
- Bản demo chạy cùng mã nguồn với bản trên máy. Khi khởi động, ứng dụng tải mô hình và cơ sở dữ liệu mẫu từ kho riêng tư trên Hugging Face.
- Cơ sở dữ liệu mẫu có 3.522 review điện thoại, 82 sản phẩm và 5.887 lượt nhắc khía cạnh.
- Dữ liệu người xem tải lên bản demo chỉ được lưu tạm và mất khi ứng dụng khởi động lại.
- Ứng dụng ngủ sau 12 giờ không có người truy cập. Lần mở tiếp theo mất vài phút để tải lại mô hình.

## 3. Dữ liệu

### 3.1. Đánh giá thu thập từ Thế Giới Di Động

Dữ liệu được thu thập từ thegioididong.com theo robots.txt của trang (trang sản phẩm được phép, giãn cách 5 giây giữa các lần truy cập). Chỉ lấy nội dung công khai, không lưu thông tin cá nhân người đánh giá. Các nền tảng không cho phép thu thập tự động (Shopee, Tiki) không được sử dụng.

| Ngành hàng | Số dòng thô | Sau làm sạch |
|---|---|---|
| Điện thoại | 4.719 | 3.522 |
| Phụ kiện | 7.264 | 5.347 |
| Laptop | 260 | 242 |
| **Tổng** | **12.243** | **9.111** |

Các bước làm sạch (`src/clean_data.py`):

| Bước | Số dòng còn lại |
|---|---|
| Dữ liệu thô | 12.243 |
| Bỏ chữ giao diện bị thu thập nhầm (567 dòng) | 11.676 |
| Bỏ review trùng | 10.427 |
| Bỏ review dưới 3 từ | 9.111 |

Thống kê mô tả:
- 504 sản phẩm; số sao trung bình 3,57; 56,5% review đạt 4–5 sao.
- Độ dài trung vị 15 từ; 95% review không quá 64 từ.

Hình thống kê ở `reports/figures/thong_ke_du_lieu.png`.

Theo ước tính bằng từ khóa, review điện thoại nhắc tới pin khoảng 31%, dịch vụ/giao hàng 22%, hiệu năng 19%, giá 14% và camera 11%.

Dữ liệu không có ngày đăng review và mã review gốc, nên không phân tích được xu hướng theo thời gian.

### 3.2. UIT-ViSFD (dữ liệu có nhãn để huấn luyện ABSA)

- 11.122 bình luận về điện thoại (nguồn Thế Giới Di Động, 2017–2020), chia sẵn train/dev/test = 7.786 / 1.112 / 2.224 (Phan et al., 2021). Bản trên Hugging Face: `visolex/ViSFD`.
- 10 khía cạnh: SCREEN, CAMERA, FEATURES, BATTERY, PERFORMANCE, STORAGE, DESIGN, PRICE, GENERAL, SER&ACC. Mỗi khía cạnh có 3 mức cảm xúc: tích cực, trung tính, tiêu cực.
- Mỗi câu được mã hóa thành một vector 10 số, mỗi số là một trong 4 lớp: không nhắc tới, tích cực, trung tính, tiêu cực.
- Nhãn `OTHERS` không thuộc khía cạnh nào. Câu chỉ có `OTHERS` được mã hóa là "không nhắc khía cạnh nào".
- STORAGE rất hiếm: 132 câu, trong đó tập test chỉ có 27 câu.

## 4. Mô hình và kết quả

Số liệu đầy đủ ở `reports/results.md`.

### 4.1. Mô hình chủ đề

- Huấn luyện trên 8.823 review thuộc cả 3 ngành hàng (các review còn ít nhất 2 từ sau khi bỏ stopword).
- BERTopic dùng embedding `bkai-foundation-models/vietnamese-bi-encoder` và phân cụm bằng KMeans. Trên review ngắn, HDBSCAN cho kết quả không ổn định: số chủ đề nhảy từ 3 đến 43, hoặc 30–45% review bị coi là ngoại lai.
- K = 10 là giá trị cho c_v và NPMI cao nhất của BERTopic khi quét K từ 5 đến 30.

| K = 10 | c_v | NPMI | Diversity |
|---|---|---|---|
| **BERTopic** | **0,624** | **0,083** | 0,812 |
| LDA | 0,590 | 0,039 | 0,760 |
| NMF (Frobenius) | 0,593 | 0,080 | 0,750 |
| NMF (KL divergence) | 0,606 | 0,066 | **0,900** |

**Nhận xét:**
- Ở cùng K = 10, BERTopic có c_v và NPMI cao nhất.
- NPMI của NMF gần bằng BERTopic, nhưng các từ chung lặp lại ở nhiều chủ đề nên độ đa dạng (diversity) thấp.
- NMF huấn luyện dưới 2 giây mỗi K trên CPU và không cần mô hình embedding.

Hình so sánh theo K: `reports/figures/topic_coherence_k_3models.png`.

10 chủ đề BERTopic (tên đặt tay theo từ khóa):

| # | Chủ đề | Số review | Từ khóa chính |
|---|---|---|---|
| 0 | Đánh giá chung: chất lượng, giá | 1.249 | sản phẩm, tốt, chất lượng, giá, dùng, ổn |
| 1 | Cáp, củ sạc, sạc dự phòng | 1.201 | dây, sạc, cáp, nhanh, cắm, bảo hành |
| 2 | Tai nghe: kết nối, lệch bên | 1.174 | kết nối, tai, bên, nghe, trái, phải |
| 3 | Bảo hành, đổi trả, hư hỏng | 1.100 | đổi, ốp, bảo hành, hàng, cửa hàng, trả |
| 4 | Pin: nóng, tụt nhanh | 1.080 | pin, nóng, tụt, hết, đầy, sạc |
| 5 | Âm thanh: bass, độ to | 835 | âm thanh, nghe, bass, tai, đeo, nhạc |
| 6 | Lỗi máy: đơ, lag, sim, wifi | 732 | đơ, màn hình, lag, lỗi, sim, wifi |
| 7 | Trải nghiệm máy: mượt, camera | 706 | mượt, đẹp, chụp, trâu, camera, cấu hình |
| 8 | Nhân viên, phục vụ | 675 | nhiệt tình, nhân viên, phục vụ, tư vấn |
| 9 | Khen ngắn "Sản phẩm tốt" | 71 | sản phẩm, tốt |

### 4.2. Phân tích cảm xúc theo khía cạnh (ABSA)

**PhoBERT đa nhiệm**
- Mô hình gốc: `vinai/phobert-base`.
- Đầu ra gồm 40 logit (10 khía cạnh × 4 lớp); hàm mất mát là trung bình cross-entropy của 10 khía cạnh.
- Câu được cắt ở 256 token.
- Huấn luyện trên Kaggle (Tesla T4) mất 8 phút 45 giây. Checkpoint chọn theo Macro-F1 trên tập dev (epoch 9/10).

**TF-IDF + SVM:** 10 bộ LinearSVC, một bộ cho mỗi khía cạnh.

Kết quả trên tập test của UIT-ViSFD (2.224 câu):

| Độ đo (test) | TF-IDF + SVM | PhoBERT |
|---|---|---|
| Macro-F1 4 lớp (trung bình 10 khía cạnh) | 0,620 | **0,643** |
| Accuracy (trung bình 10 khía cạnh) | 0,879 | **0,916** |
| F1 phát hiện khía cạnh (micro) | 0,851 | **0,908** |
| F1 cảm xúc theo khía cạnh (micro) | 0,734 | **0,816** |
| Đúng cả 10 khía cạnh | 0,305 | **0,451** |

Ma trận nhầm lẫn: `reports/figures/phobert_confusion_test.png`, `reports/figures/svm_confusion_test.png`. F1 theo từng khía cạnh: `reports/phobert/`.

### 4.3. So sánh với LLM zero-shot

Thí nghiệm chạy Gemini 3.5 Flash-Lite (bản miễn phí, không có ví dụ mẫu trong prompt, đầu ra theo JSON schema) trên 200 câu test phân tầng của UIT-ViSFD. Ba mô hình được chấm bằng cùng một hàm đánh giá.

| 200 câu | Gemini 3.5 Flash-Lite | PhoBERT | SVM |
|---|---|---|---|
| Macro-F1 4 lớp | **0,704** | 0,649 | 0,572 |
| F1 phát hiện khía cạnh (micro) | 0,882 | **0,903** | 0,830 |
| F1 cảm xúc (micro) | 0,771 | **0,809** | 0,695 |
| Đúng cả 10 khía cạnh | 0,310 | **0,430** | 0,230 |
| Thời gian mỗi câu (trung vị) | 1,26 giây | khoảng 70–80 ms (CPU) | khoảng 10 ms |

**Nhận xét:**
- LLM cao hơn ở Macro-F1 nhờ các khía cạnh hiếm (STORAGE 0,754 so với 0,296 của PhoBERT).
- PhoBERT cao hơn ở các độ đo micro và ở tỷ lệ đúng cả câu.
- LLM gán thừa khía cạnh (precision 0,829, recall 0,943). LLM cũng yếu ở lớp Trung tính: 24/28 câu PRICE trung tính kiểu "tốt trong tầm giá" bị gán là khen.
- Chi phí quy đổi theo giá bản trả phí khoảng 0,36 USD cho 1.000 review.

### 4.4. Lỗi đã quan sát

- "giá hơi cao" bị dự đoán là PRICE tích cực, độ tin cậy 42%.
- STORAGE gần như không bao giờ được dự đoán: F1 phát hiện trên tập test là 0,069, và không có lượt nào trên 3.522 review đã thu thập.
- Lớp Trung tính gần như chỉ xuất hiện ở PRICE và CAMERA.
- BERTopic gom review theo từ ngữ chứ không theo cảm xúc: một review dài toàn lời khen về pin vẫn có thể rơi vào chủ đề "Pin: nóng, tụt nhanh". Khen hay chê do mô hình ABSA xác định.
- Chủ đề của các câu rất ngắn kém tin cậy.

## 5. Hệ thống

### 5.1. Các trang

| Trang | Chức năng |
|---|---|
| Trang chủ | Giới thiệu vấn đề và giải pháp, ví dụ kết quả, cách dùng 3 bước, liên kết tới các chức năng, số liệu cơ sở dữ liệu, thông tin mô hình |
| Phân tích nhanh | Nhập một review và nhận về các thẻ khía cạnh có màu (Khen/Chê/Trung tính, độ tin cậy) cùng chủ đề và từ khóa. Có 4 ví dụ mẫu và phần chi tiết kỹ thuật |
| Tải dữ liệu | Tải lên CSV/Excel (tối đa 5.000 dòng), tự đoán cột nội dung, sản phẩm, hãng, số sao; phân tích hàng loạt có thanh tiến độ; tải kết quả về CSV/Excel; lưu thành bộ dữ liệu trong cơ sở dữ liệu |
| Dashboard | Lọc theo bộ dữ liệu, hãng, sản phẩm, số sao. Gồm 4 chỉ số tổng quan; biểu đồ khen/chê theo khía cạnh; phân bố số sao; chủ đề chính; "Vấn đề cần chú ý" (3 khía cạnh bị chê nhiều nhất kèm review tiêu biểu); xem review theo khía cạnh |
| So sánh | Chọn 2 sản phẩm và so tỷ lệ khen theo từng khía cạnh. Mỗi máy cần ít nhất 5 lượt nhắc; chênh từ 10 điểm phần trăm mới tính là "hơn". Có biểu đồ dumbbell, bảng số liệu và review tiêu biểu mỗi bên |

Màu cảm xúc chọn cho người mù màu đỏ-lục:
- Khen màu xanh dương, chê màu đỏ, trung tính màu xám.
- Màu luôn đi kèm chữ, và biểu đồ nào cũng có tooltip và bảng số liệu.
- Trang So sánh dùng tím cho máy thứ nhất và cam cho máy thứ hai.

Ảnh chụp các trang: `reports/figures/app_*.png`.

### 5.2. Kiến trúc

```
Streamlit (giao diện, 5 trang)
   │
   ├── src/preprocess.py   → chuẩn hóa, tách từ (dùng chung khi huấn luyện và khi chạy)
   ├── src/inference.py    → PhoBERT (ABSA) + BERTopic (chủ đề)
   └── src/db.py           → SQLite: sản phẩm, review, kết quả
```

- Mô hình chỉ được nạp một lần và giữ trong bộ nhớ đệm của Streamlit.
- Trang chủ, Dashboard và So sánh đọc từ cơ sở dữ liệu và không nạp mô hình.
- Chế độ mô hình giả (`ABSA_MOCK=1`) trả kết quả đúng định dạng, để chạy thử giao diện trên máy chưa có mô hình.

### 5.3. Cơ sở dữ liệu

| Bảng | Các cột chính |
|---|---|
| `products` | id, name, brand, category |
| `reviews` | id, product_id, content, stars, source, source_id, topic_id, topic_model, created_at |
| `predictions` | review_id, aspect, sentiment, label (1–3), confidence, model_version |

- Mỗi review có đúng một chủ đề, nên `topic_id` nằm ở bảng `reviews`.
- Bảng `predictions` chỉ lưu các khía cạnh được nhắc tới.
- Cột `source` phân biệt dữ liệu mẫu (`tgdd_mau`) với các bộ dữ liệu người dùng tải lên.

### 5.4. Thời gian xử lý (CPU, máy cá nhân)

| Việc | Thời gian |
|---|---|
| Nạp PhoBERT + BERTopic | khoảng 11 giây (một lần) |
| 1 review | khoảng 150 ms có chủ đề, khoảng 74 ms không có chủ đề |
| 1.000 review | 94–97 giây có chủ đề, 39 giây không có chủ đề |
| 3.522 review bằng PhoBERT trên GPU T4 | 1,8 giây |

Người đọc 3.522 review mẫu (92.652 từ) với tốc độ 200 từ/phút mất khoảng 7,7 giờ. Hệ thống xử lý cùng lượng review này trong khoảng 5,5 phút trên CPU.

## 6. Kiểm thử

- 62 ca kiểm thử ứng dụng chia 8 nhóm: Phân tích nhanh, Tải dữ liệu, phân tích hàng loạt, Dashboard, So sánh, cơ sở dữ liệu, mô hình, Trang chủ. Tất cả đều đạt. Chi tiết ở `reports/test_cases.md`.
- Các ca biên gồm:
  - Nội dung đầu vào: review rỗng, chỉ có emoji, chỉ có "ok", dài trên 256 token.
  - File tải lên: CSV ở các bảng mã UTF-8/UTF-16/cp1258, nhiều kiểu dấu phân cách; file trống, file chỉ có tiêu đề, file nhị phân đổi đuôi, Excel giả.
  - Dữ liệu và thao tác: số sao sai, ghi đè và xóa bộ dữ liệu.
- Mô hình PhoBERT nạp trên máy cá nhân cho dự đoán khớp 100% với kết quả trên Kaggle.
- Các script kiểm thử nằm trong `tests/`; mô tả từng script ở `tests/README.md`.

## 7. Cấu trúc thư mục

```
do-an/
├── app/                     # ứng dụng Streamlit
│   ├── Home.py              # Trang chủ (điểm chạy ứng dụng)
│   ├── common.py            # nạp mô hình, kết nối CSDL, màu, định dạng số, hàm dùng chung
│   ├── upload_utils.py      # đọc CSV/Excel tải lên, đoán cột
│   ├── requirements.txt     # thư viện cho máy chủ Linux (Streamlit Cloud)
│   └── pages/               # Phân tích nhanh, Tải dữ liệu, Dashboard, So sánh
├── src/
│   ├── clean_data.py        # làm sạch dữ liệu thu thập
│   ├── data_stats.py        # thống kê mô tả dữ liệu
│   ├── preprocess.py        # tiền xử lý tiếng Việt (dùng chung khi huấn luyện và khi chạy)
│   ├── topic_model.py       # LDA, BERTopic
│   ├── topic_nmf.py         # NMF (so sánh)
│   ├── topic_names.json     # tên 10 chủ đề BERTopic
│   ├── download_visfd.py    # tải UIT-ViSFD
│   ├── evaluate.py          # mã hóa nhãn và độ đo ABSA
│   ├── absa_baseline.py     # TF-IDF + SVM
│   ├── prepare_kaggle.py    # chuẩn bị dữ liệu huấn luyện PhoBERT trên Kaggle
│   ├── inference.py         # dự đoán review mới (PhoBERT + BERTopic)
│   ├── db.py                # cơ sở dữ liệu SQLite
│   ├── llm_zero_shot.py     # so sánh với Gemini zero-shot
│   └── remote_assets.py     # tải mô hình từ Hugging Face cho bản demo
├── notebooks/               # notebook fine-tune PhoBERT trên Kaggle + hướng dẫn
├── deploy/                  # đưa mô hình lên Hugging Face, hướng dẫn triển khai
├── tests/                   # script kiểm thử
├── reports/                 # kết quả: results.md, test_cases.md, bảng CSV, hình
└── requirements.txt         # thư viện (Python 3.12, Windows)
```

Thư mục `data/` (dữ liệu) và `models/` (mô hình, PhoBERT khoảng 540 MB) không nằm trong repo.

## 8. Cài đặt và chạy

Môi trường đã dùng: Python 3.12, Windows, PyTorch bản CPU. Các phiên bản chính: underthesea 9.5.0, transformers 5.26.0, torch 2.15.0+cpu, bertopic 0.17.4, sentence-transformers 6.3.0, streamlit 1.68.0. Danh sách đầy đủ ở `requirements.txt`.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:PYTHONIOENCODING="utf-8"
streamlit run app/Home.py
```

- Ứng dụng đọc mô hình từ `models/phobert-absa/` và `models/bertopic/`, dữ liệu mẫu từ `data/`.
- Lần đầu nạp BERTopic, ứng dụng tải mô hình embedding khoảng 540 MB từ Hugging Face.
- Chạy với mô hình giả: `$env:ABSA_MOCK="1"`.

Quy trình tạo lại dữ liệu và mô hình:

```powershell
python src/clean_data.py --input data/raw --output data/processed   # 9.111 review
python src/preprocess.py                                            # tách từ
python src/topic_model.py                                           # LDA, BERTopic
python src/topic_nmf.py --write                                     # NMF
python src/download_visfd.py                                        # UIT-ViSFD
python src/absa_baseline.py                                         # TF-IDF + SVM
python src/prepare_kaggle.py                                        # dữ liệu cho notebook PhoBERT (Kaggle)
python src/db.py --reset                                            # nạp dữ liệu mẫu vào SQLite
python src/inference.py --benchmark --n 1000                        # đo thời gian
```

Fine-tune PhoBERT trên Kaggle: xem `notebooks/HUONG_DAN_KAGGLE.md`. Triển khai bản demo: xem `deploy/HUONG_DAN_DEPLOY.md`.

## 9. Hạn chế và hướng phát triển

**Hạn chế**
- Mô hình ABSA được huấn luyện trên UIT-ViSFD (bình luận điện thoại 2017–2020). Trên dữ liệu mới thu thập chưa có tập kiểm thử được gán nhãn, nên chưa đo được độ lệch miền.
- Hệ thống nhận ra khía cạnh Bộ nhớ (STORAGE) kém, và lớp Trung tính còn yếu.
- Dữ liệu không có ngày đăng nên chưa phân tích được xu hướng theo thời gian.
- Chưa có phản hồi từ người bán thật. Hiệu quả tiết kiệm thời gian mới là ước tính.
- Chưa có tài khoản người dùng. Dữ liệu tải lên bản demo không được lưu lâu dài.
- File CSV không có dòng tiêu đề sẽ bị mất dòng đầu. Số sao lẻ ("4,5") được làm tròn.

**Hướng phát triển**
- Kết nối API chính thức của các sàn (Shopee Open Platform, Lazada Open Platform) thay cho việc tải file.
- Dùng LLM để gán nhãn nháp hoặc phân tích kiểu few-shot cho các khía cạnh hiếm.
- Gán nhãn tập kiểm thử trên dữ liệu mới và mở rộng sang ngành hàng khác.
- Thêm đăng nhập, dữ liệu riêng cho từng người bán, và cảnh báo khi lời chê tăng đột biến.

## 10. Tài liệu tham khảo

1. Phan, L. L., et al. (2021). SA2SL: From aspect-based sentiment analysis to social listening system for business intelligence. *KSEM 2021*, 647–658.
2. Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. *Findings of EMNLP 2020*.
3. Grootendorst, M. (2022). BERTopic: Neural topic modeling with a class-based TF-IDF procedure. arXiv:2203.05794.
4. Nguyen, T. Q. G. (2025). Topic classification of Vietnamese product reviews in e-commerce using PhoBERT. *Journal of Marketing Analytics, 13*(2), 371–385.
5. Dynamic topic modeling for aspect categorization in ABSA using BERTopic on hotel reviews. *Procedia Computer Science* (2026).
6. Product insights from customer-generated data using BERTopic and XLM-T: An experiment on Turkish reviews (2024).
7. Exploring the power of topic modeling techniques in analyzing customer reviews: A comparative analysis. arXiv:2308.11520.
