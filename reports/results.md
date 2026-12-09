# Kết quả thực nghiệm

<!-- DATA_START -->
## Dữ liệu tự thu thập (Thế Giới Di Động)

Nguồn: thegioididong.com (robots.txt cho phép trang sản phẩm, crawl-delay 5 giây). Làm sạch bằng `src/clean_data.py`; thống kê và hình bằng `src/data_stats.py`. Không có ngày đăng review (cột `scraped_at` là thời điểm crawl).

### Các bước làm sạch

| Bước | Số review còn lại | Bỏ đi |
|---|---|---|
| 0. Dữ liệu thô | 12.243 |  |
| 1. Bỏ review rỗng | 12.243 | 0 |
| 2. Bỏ chữ giao diện crawl nhầm | 11.676 | 567 |
| 3. Bỏ review trùng lặp | 10.427 | 1.249 |
| 4. Bỏ review dưới 3 từ (tập phân tích) | 9.111 | 1.316 |

### Thống kê theo ngành hàng (tập phân tích)

| Ngành hàng | Số review | Số sản phẩm | Số hãng/loại | Sao TB | % 4–5 sao | % 1–2 sao | Số từ trung vị | Số từ TB |
|---|---|---|---|---|---|---|---|---|
| Phụ kiện | 5.347 | 352 | 8 | 3,65 | 59,9 | 24,4 | 13 | 18,7 |
| Điện thoại | 3.522 | 82 | 11 | 3,46 | 51,7 | 27,1 | 18 | 26,3 |
| Laptop | 242 | 70 | 6 | 3,37 | 50,0 | 27,7 | 19 | 30,0 |
| Tổng | 9.111 | 504 | 25 | 3,57 | 56,5 | 25,5 | 15 | 21,9 |

Điện thoại (3.522 review, 82 sản phẩm) theo hãng: Apple 1.457, Xiaomi 652, Samsung 327, Mobell 245, Masstel 179, Nokia 170, OPPO 149, realme 147, HONOR 109, vivo 75, Tecno 12.

Độ dài review: trung vị 15 từ, 95% review không quá 64 từ, dài nhất 588 từ; 162 review dài hơn 100 từ.

Hình: `reports/figures/thong_ke_du_lieu.png`.
<!-- DATA_END -->

<!-- TOPIC_START -->
## Mô hình chủ đề (LDA, BERTopic)

Dữ liệu: 8,823 review TGDĐ (điện thoại, phụ kiện, laptop) còn ít nhất 2 từ sau khi bỏ stopword, trên tổng 9,111 review của `reviews_analysis.csv`. Tiền xử lý: `src/preprocess.py` phiên bản 1.0. Coherence tính trên top 10 từ mỗi chủ đề, cùng tập văn bản và cùng dictionary cho mọi mô hình. Diversity = số từ khác nhau / (số chủ đề × 10).

### So sánh tại số chủ đề đã chọn

| Mô hình | Số chủ đề | c_v | NPMI | Diversity |
|---|---|---|---|---|
| BERTopic | 10 | 0.6241 | 0.0826 | 0.812 |
| LDA (cùng K) | 10 | 0.5905 | 0.0389 | 0.760 |
| LDA (K có c_v cao nhất) | 5 | 0.6301 | 0.0833 | 0.820 |

### Quét số chủ đề K

| K | c_v BERTopic | c_v LDA | NPMI BERTopic | NPMI LDA | Diversity BERTopic | Diversity LDA |
|---|---|---|---|---|---|---|
| 5 | 0.5921 | 0.6301 | 0.0494 | 0.0833 | 0.957 | 0.820 |
| 8 | 0.5601 | 0.5665 | 0.0564 | 0.0366 | 0.829 | 0.738 |
| 10 | 0.6241 | 0.5905 | 0.0826 | 0.0389 | 0.812 | 0.760 |
| 12 | 0.5794 | 0.5802 | 0.0551 | 0.0481 | 0.802 | 0.742 |
| 15 | 0.5948 | 0.5680 | 0.0689 | 0.0272 | 0.821 | 0.753 |
| 20 | 0.5778 | 0.5570 | 0.0603 | 0.0023 | 0.805 | 0.760 |
| 25 | 0.5275 | 0.5446 | 0.0267 | -0.0018 | 0.812 | 0.744 |
| 30 | 0.5076 | 0.5184 | 0.0123 | -0.0241 | 0.793 | 0.787 |

Cấu hình BERTopic: embedding `bkai-foundation-models/vietnamese-bi-encoder` trên văn bản đã tách từ, UMAP (n_neighbors=15, n_components=5, min_dist=0, cosine), KMeans, c-TF-IDF với reduce_frequent_words. LDA (gensim): dictionary bỏ từ xuất hiện < 5 review hoặc > 50% review, passes=10, alpha/eta tự học.

Vì sao dùng KMeans thay HDBSCAN (thử nghiệm 7/12/2026, cùng embedding): HDBSCAN (eom) rất nhạy với min_cluster_size trên review ngắn: 30 → 55 chủ đề, 35% ngoại lai, c_v 0,418; 40 → 43 chủ đề, 33% ngoại lai, c_v 0,439; 50–120 → chỉ 3–5 chủ đề, một cụm chiếm hơn 90% review. Chế độ leaf cho 26–35 chủ đề nhưng 41–45% review là ngoại lai. KMeans không có ngoại lai, kết quả ổn định và điều khiển được số chủ đề.

Chọn K = 10 cho BERTopic: trong dải quét, đây là K có c_v và NPMI cao nhất của BERTopic, và số chủ đề vừa đủ để hiển thị trên dashboard. Ở cùng K, BERTopic có NPMI và diversity cao hơn LDA (từ khóa giữa các chủ đề ít trùng lặp hơn). LDA đạt c_v cao nhất ở K = 5, nhưng 5 chủ đề quá thô cho người bán.

Quan sát: một cụm nhỏ gồm gần như toàn câu "Sản phẩm tốt" (66 review giống hệt nhau ở nhiều sản phẩm). Review khen chung chung chiếm tỷ lệ đáng kể và không cho biết khía cạnh cụ thể; đây là lý do cần ABSA bên cạnh mô hình chủ đề.

### Danh sách chủ đề BERTopic

| ID | Tên chủ đề | Số review | Từ khóa |
|---|---|---|---|
| 0 | Đánh giá chung: chất lượng, giá | 1,249 | sản_phẩm, tốt, chất_lượng, giá, dùng, ổn, đẹp, hài_lòng, sử_dụng, xài |
| 1 | Cáp, củ sạc, sạc dự phòng | 1,201 | dây, sạc, cáp, nhanh, cắm, vô, bảo_hành, đầu, đổi, cổng |
| 2 | Tai nghe: kết nối, lệch bên | 1,174 | kết_nối, tai, bên, nghe, trái, phải, loa, rè, nhỏ, tiếng |
| 3 | Bảo hành, đổi trả, hư hỏng | 1,100 | đổi, ốp, bảo_hành, hàng, muốn, bán, mua, tgdd, cửa_hàng, trả |
| 4 | Pin: nóng, tụt nhanh | 1,080 | pin, nóng, tụt, hết, đầy, sạc, nhanh, đêm, tuột, lần |
| 5 | Âm thanh: bass, độ to | 835 | âm_thanh, nghe, bass, tai, đeo, nhạc, rõ, to, giá, ồn |
| 6 | Lỗi máy: đơ, lag, sim, wifi | 732 | đơ, màn_hình, máy, lag, lỗi, sim, khởi_động, wifi, cảm_ứng, gọi |
| 7 | Trải nghiệm máy: mượt, camera | 706 | mượt, đẹp, chụp, trâu, camera, máy, pin, màn_hình, ổn, cấu_hình |
| 8 | Nhân viên, phục vụ | 675 | nhiệt_tình, nhân_viên, phục_vụ, chu_đáo, tư_vấn, thân_thiện, hàng, sản_phẩm, tgdd, tốt |
| 9 | Khen ngắn "Sản phẩm tốt" | 71 | sản_phẩm, tốt, phảm, dơ, sản, điểm |

### Chủ đề LDA (K = 5, mô hình LDA có c_v cao nhất, lưu ở `models/lda/`)

| ID | Từ khóa |
|---|---|
| 0 | mua, đổi, máy, bảo_hành, lỗi, về, khác, ngày, tháng, hàng |
| 1 | sạc, pin, mua, dùng, nhanh, tháng, dây, hết, máy, lần |
| 2 | nghe, tai, bên, kết_nối, âm_thanh, phải, nhạc, đeo, nhỏ, mua |
| 3 | tốt, sản_phẩm, dùng, đẹp, giá, chất_lượng, xài, ốp, ổn, sử_dụng |
| 4 | nhân_viên, hàng, tốt, sản_phẩm, nhiệt_tình, hài_lòng, tư_vấn, giao, phục_vụ, chất_lượng |

So sánh định tính: từ khóa LDA lẫn nhiều từ chung (mua, dùng, máy, tháng, tốt) ở nhiều chủ đề, ví dụ chủ đề 1 trộn sạc, pin và dây; BERTopic tách được các nhóm rõ hơn (pin, cáp sạc, tai nghe, âm thanh, lỗi máy, nhân viên). Lưu ý hai mô hình ở đây khác K; khi so cùng K = 10, BERTopic có diversity cao hơn LDA (bảng quét K).

Hình: `figures/topic_coherence_k.png`, `figures/bertopic_topic_sizes.png`, `figures/bertopic_topic_words.png`.
<!-- TOPIC_END -->

<!-- ABSA_SVM_START -->
## ABSA baseline: TF-IDF + SVM (UIT-ViSFD)

Dữ liệu: UIT-ViSFD, chia gốc train/dev/test = 7,786 / 1,112 / 2,224 bình luận. Nhãn: 10 khía cạnh × 4 lớp (`data/external/label_config.json`). Tiền xử lý `preprocess_classic` phiên bản 1.0. Đánh giá bằng `src/evaluate.py` (dùng chung với PhoBERT).

### Phân bố nhãn

| Khía cạnh | Train | Dev | Test | Tích cực | Trung tính | Tiêu cực |
|---|---|---|---|---|---|---|
| SCREEN (Màn hình) | 949 | 121 | 269 | 712 | 85 | 542 |
| CAMERA (Camera) | 2,146 | 296 | 588 | 1,749 | 395 | 886 |
| FEATURES (Tính năng) | 2,642 | 381 | 711 | 1,100 | 283 | 2,351 |
| BATTERY (Pin) | 3,604 | 504 | 1,014 | 2,884 | 492 | 1,746 |
| PERFORMANCE (Hiệu năng) | 4,140 | 582 | 1,172 | 3,182 | 552 | 2,160 |
| STORAGE (Bộ nhớ) | 91 | 14 | 27 | 88 | 15 | 29 |
| DESIGN (Thiết kế) | 1,378 | 187 | 398 | 1,408 | 117 | 438 |
| PRICE (Giá) | 2,061 | 252 | 569 | 843 | 1,608 | 431 |
| GENERAL (Tổng thể) | 4,866 | 689 | 1,381 | 5,159 | 407 | 1,370 |
| SER&ACC (Dịch vụ & phụ kiện) | 1,995 | 290 | 593 | 1,999 | 147 | 732 |

STORAGE chỉ có 132 câu (14 câu trong dev, 27 câu trong test), nên F1 của khía cạnh này dao động mạnh và kém tin cậy.

### Cấu hình

- Đặc trưng: `word+char` (TF-IDF từ 1–2 gram + TF-IDF ký tự 2–5 gram, sublinear tf), 53,190 chiều. Chọn theo macro-F1 trung bình trên dev.
- LinearSVC riêng cho từng khía cạnh; C ∈ [0.03, 0.1, 0.3, 1.0, 3.0], class_weight ∈ {none, balanced} chọn trên dev.
- Tham số đã chọn: BATTERY: C=3.0, balanced, CAMERA: C=0.3, balanced, DESIGN: C=0.1, balanced, FEATURES: C=0.1, balanced, GENERAL: C=1.0, PERFORMANCE: C=0.1, balanced, PRICE: C=0.1, balanced, SCREEN: C=0.3, balanced, SER&ACC: C=0.3, balanced, STORAGE: C=0.1, balanced.
- Huấn luyện 12.9 giây; dự đoán trên CPU (gồm tiền xử lý, sau lần gọi đầu nạp bộ tách từ): 1 review 8 ms (TB 20 lần), 1.000 review 3.3 giây.

Nhận xét: SVM gần như không dự đoán lớp Trung tính (trừ PRICE), vì lớp này ít mẫu và thường không có từ cảm xúc rõ ràng; phần lớn lỗi còn lại là bỏ sót khía cạnh (nhãn thật có cảm xúc nhưng dự đoán "không nhắc"). STORAGE, DESIGN, SCREEN có F1 thấp nhất.

### Kết quả trên tập test

| Khía cạnh | Số câu nhắc | Accuracy | Precision | Recall | F1 (4 lớp) | F1 phát hiện | F1 cảm xúc |
|---|---|---|---|---|---|---|---|
| SCREEN (Màn hình) | 269 | 0.9299 | 0.5755 | 0.5699 | 0.5725 | 0.7519 | 0.4408 |
| CAMERA (Camera) | 588 | 0.9119 | 0.7377 | 0.7129 | 0.7241 | 0.9215 | 0.6414 |
| FEATURES (Tính năng) | 711 | 0.8534 | 0.6408 | 0.5836 | 0.6039 | 0.8274 | 0.4968 |
| BATTERY (Pin) | 1,014 | 0.8696 | 0.7219 | 0.6874 | 0.6967 | 0.9325 | 0.6138 |
| PERFORMANCE (Hiệu năng) | 1,172 | 0.7936 | 0.6831 | 0.6517 | 0.6606 | 0.8650 | 0.5952 |
| STORAGE (Bộ nhớ) | 27 | 0.9910 | 0.6649 | 0.4026 | 0.4537 | 0.5500 | 0.2730 |
| DESIGN (Thiết kế) | 398 | 0.9092 | 0.6747 | 0.5163 | 0.5511 | 0.7607 | 0.4164 |
| PRICE (Giá) | 569 | 0.8934 | 0.7658 | 0.7249 | 0.7440 | 0.8542 | 0.6743 |
| GENERAL (Tổng thể) | 1,381 | 0.7518 | 0.6763 | 0.5886 | 0.6091 | 0.8233 | 0.5707 |
| SER&ACC (Dịch vụ & phụ kiện) | 593 | 0.8889 | 0.6025 | 0.5621 | 0.5793 | 0.8088 | 0.4599 |
| **Trung bình** | | 0.8793 | 0.6743 | 0.6000 | **0.6195** | 0.8095 | 0.5182 |

| Độ đo tổng | Giá trị |
|---|---|
| Macro-F1 4 lớp (TB 10 khía cạnh) | 0.6195 |
| Accuracy (TB 10 khía cạnh) | 0.8793 |
| Precision macro | 0.6743 |
| Recall macro | 0.6000 |
| F1 phát hiện khía cạnh (macro) | 0.8095 |
| F1 phát hiện khía cạnh (micro) | 0.8510 |
| F1 cảm xúc theo khía cạnh (macro) | 0.5182 |
| F1 cảm xúc theo khía cạnh (micro) | 0.7335 |
| Đúng cả 10 khía cạnh | 0.3049 |

Trên tập dev: Macro-F1 4 lớp 0.6105, F1 phát hiện khía cạnh (micro) 0.8571, F1 cảm xúc (micro) 0.7450.

Định nghĩa: F1 (4 lớp) là macro-F1 trên 4 lớp của từng khía cạnh. F1 phát hiện: nhị phân có nhắc/không nhắc khía cạnh. F1 cảm xúc: macro-F1 trên 3 lớp cảm xúc, câu nhắc khía cạnh mà mô hình bỏ sót bị tính là sai. Hình: `figures/svm_confusion_test.png`.
<!-- ABSA_SVM_END -->

<!-- ABSA_PHOBERT_START -->
## ABSA chính: PhoBERT fine-tune (UIT-ViSFD)

- Mô hình: `vinai/phobert-base` fine-tune đa nhiệm (10 khía cạnh × 4 lớp), phiên bản `phobert-absa-20261207-ep9`.
- Tiền xử lý: `preprocess()` phiên bản 1.0, tách từ sẵn trên máy cá nhân.
- Siêu tham số: lr 3e-05, batch 32, max_len 256, tối đa 10 epoch
  (dừng sớm sau 3 epoch không tăng), warmup 0.1, weight decay 0.01,
  class_weight None, seed 42, fp16 True.
- Checkpoint chọn theo Macro-F1 4 lớp trên dev: **epoch 9** (dev 0.6427).
- Thiết bị: Tesla T4. Thời gian huấn luyện 8:25, tổng notebook 8:45.
- Thư viện: python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2, tokenizers 0.23.3, numpy 2.1.3, pandas 2.3.3, scikit-learn 1.6.1, cuda 13.0.

### Kết quả trên tập test (2,224 câu)

| Khía cạnh | Số câu nhắc | Accuracy | Precision | Recall | F1 (4 lớp) | F1 phát hiện | F1 cảm xúc |
|---|---|---|---|---|---|---|---|
| SCREEN (Màn hình) | 269 | 0.9505 | 0.6179 | 0.6462 | 0.6312 | 0.8392 | 0.5157 |
| CAMERA (Camera) | 588 | 0.9460 | 0.8121 | 0.7566 | 0.7575 | 0.9637 | 0.6810 |
| FEATURES (Tính năng) | 711 | 0.8970 | 0.6318 | 0.6478 | 0.6390 | 0.8928 | 0.5354 |
| BATTERY (Pin) | 1,014 | 0.9114 | 0.7101 | 0.7109 | 0.6875 | 0.9649 | 0.5933 |
| PERFORMANCE (Hiệu năng) | 1,172 | 0.8552 | 0.7917 | 0.6953 | 0.6907 | 0.9131 | 0.6204 |
| STORAGE (Bộ nhớ) | 27 | 0.9879 | 0.3721 | 0.2638 | 0.2735 | 0.0690 | 0.0333 |
| DESIGN (Thiết kế) | 398 | 0.9451 | 0.6447 | 0.6081 | 0.6206 | 0.8804 | 0.5023 |
| PRICE (Giá) | 569 | 0.9191 | 0.7844 | 0.8164 | 0.7991 | 0.9152 | 0.7421 |
| GENERAL (Tổng thể) | 1,381 | 0.8377 | 0.8203 | 0.6891 | 0.7070 | 0.8939 | 0.6711 |
| SER&ACC (Dịch vụ & phụ kiện) | 593 | 0.9137 | 0.6400 | 0.6108 | 0.6232 | 0.8495 | 0.5146 |
| **Trung bình** | | 0.9164 | 0.6825 | 0.6445 | **0.6429** | 0.8182 | 0.5409 |

| Độ đo tổng | Giá trị |
|---|---|
| Macro-F1 4 lớp (TB 10 khía cạnh) | 0.6429 |
| Accuracy (TB 10 khía cạnh) | 0.9164 |
| Precision macro | 0.6825 |
| Recall macro | 0.6445 |
| F1 phát hiện khía cạnh (macro) | 0.8182 |
| F1 phát hiện khía cạnh (micro) | 0.9075 |
| F1 cảm xúc theo khía cạnh (macro) | 0.5409 |
| F1 cảm xúc theo khía cạnh (micro) | 0.8159 |
| Đúng cả 10 khía cạnh | 0.4510 |

### So sánh với TF-IDF + SVM (cùng `evaluate()`, cùng tập test)

| Độ đo (test) | TF-IDF + SVM | PhoBERT | Chênh lệch |
|---|---|---|---|
| Macro-F1 4 lớp (TB 10 khía cạnh) | 0.6195 | 0.6429 | +0.0234 |
| F1 phát hiện khía cạnh (micro) | 0.8510 | 0.9075 | +0.0565 |
| F1 phát hiện khía cạnh (macro) | 0.8095 | 0.8182 | +0.0087 |
| F1 cảm xúc theo khía cạnh (micro) | 0.7335 | 0.8159 | +0.0824 |
| F1 cảm xúc theo khía cạnh (macro) | 0.5182 | 0.5409 | +0.0227 |
| Đúng cả 10 khía cạnh | 0.3049 | 0.4510 | +0.1461 |

Trên tập dev: Macro-F1 4 lớp 0.6427, F1 phát hiện (micro) 0.9103, F1 cảm xúc (micro) 0.8176.

### Log huấn luyện

|   epoch |   train_loss |   dev_macro_f1_4class |   dev_detect_f1_micro |   dev_sentiment_f1_micro |   dev_exact_match |   train_seconds |   dev_seconds | best   |
|--------:|-------------:|----------------------:|----------------------:|-------------------------:|------------------:|----------------:|--------------:|:-------|
|       1 |       0.9235 |                0.2913 |                0.5235 |                   0.4544 |            0.0378 |         49.9000 |        1.3000 | True   |
|       2 |       0.5365 |                0.4860 |                0.8189 |                   0.7034 |            0.2725 |         49.2000 |        1.9000 | True   |
|       3 |       0.3784 |                0.5421 |                0.8862 |                   0.7511 |            0.3687 |         48.6000 |        1.1000 | True   |
|       4 |       0.3042 |                0.5940 |                0.9012 |                   0.7835 |            0.4101 |         49.7000 |        1.1000 | True   |
|       5 |       0.2567 |                0.6017 |                0.9017 |                   0.7920 |            0.4263 |         49.2000 |        1.0000 | True   |
|       6 |       0.2203 |                0.6192 |                0.9065 |                   0.8067 |            0.4433 |         49.5000 |        1.0000 | True   |
|       7 |       0.1948 |                0.6258 |                0.9091 |                   0.8113 |            0.4487 |         49.3000 |        1.0000 | True   |
|       8 |       0.1750 |                0.6388 |                0.9098 |                   0.8160 |            0.4550 |         49.5000 |        1.0000 | True   |
|       9 |       0.1617 |                0.6427 |                0.9103 |                   0.8176 |            0.4532 |         49.3000 |        1.0000 | True   |
|      10 |       0.1540 |                0.6411 |                0.9081 |                   0.8158 |            0.4496 |         49.3000 |        0.8000 | False  |

### Dự đoán cho 3,522 review điện thoại

|             |   nhắc đến (%) |   tích cực |   trung tính |   tiêu cực |
|:------------|---------------:|-----------:|-------------:|-----------:|
| SCREEN      |            5.4 |        100 |            0 |         90 |
| CAMERA      |            8.5 |        139 |           13 |        146 |
| FEATURES    |           20.8 |        140 |            1 |        593 |
| BATTERY     |           29   |        290 |            2 |        730 |
| PERFORMANCE |           24   |        314 |            1 |        529 |
| STORAGE     |            0   |          0 |            0 |          0 |
| DESIGN      |            9.5 |        236 |            0 |        100 |
| PRICE       |            9.8 |         92 |          113 |        140 |
| GENERAL     |           40   |       1050 |           14 |        345 |
| SER&ACC     |           20.1 |        340 |            0 |        369 |

Thời gian dự đoán: 1.8 giây trên cuda.

Kiểm tra trên máy cá nhân (CPU, transformers 5.26.0, nạp `models/phobert-absa` bằng `from_pretrained`): dự đoán khớp 100% với Kaggle trên 300 câu test, và khớp 100% với `predictions_absa.csv` trên 200 review khi tiền xử lý lại từ văn bản gốc bằng `preprocess()`. Nạp mô hình khoảng 14 giây; dự đoán 1 review khoảng 40 ms (gồm tiền xử lý).

Nhận xét: PhoBERT hơn SVM ở mọi độ đo tổng, rõ nhất ở F1 cảm xúc (micro, +0,082) và tỷ lệ câu đúng cả 10 khía cạnh (+0,146). STORAGE vẫn rất kém (F1 phát hiện 0,069) vì chỉ có 91 câu train; trên review điện thoại crawl, mô hình không gán STORAGE cho review nào. Lớp Trung tính gần như chỉ được dự đoán ở PRICE và CAMERA.

Hình: `figures/phobert_confusion_test.png`. File chi tiết: `reports/phobert/` (F1 theo khía cạnh dev/test, log huấn luyện, dự đoán từng câu test).
<!-- ABSA_PHOBERT_END -->

<!-- ABSA_LLM_START -->
## ABSA: PhoBERT so với LLM zero-shot (Gemini, bản miễn phí)

Script: `python src/llm_zero_shot.py --run` rồi `--score --write`. Mô hình LLM: `gemini-3.5-flash-lite` (phiên bản trả về: gemini-3.5-flash-lite), gọi qua Gemini API bản miễn phí, zero-shot (prompt chỉ có định nghĩa 10 khía cạnh và 4 lớp, không có ví dụ), đầu ra ép theo JSON schema, prompt phiên bản 1.0, ngày gọi API: 2026-12-08. LLM nhận câu gốc; PhoBERT (`phobert-absa-20261207-ep9`) và SVM nhận câu qua `src/preprocess.py` như khi dùng thật. Cả ba được chấm bằng cùng `evaluate()` (`src/evaluate.py`).

**Mẫu:** 200 câu thuộc tập **test** UIT-ViSFD, seed 42, phân tầng: mỗi khía cạnh ít nhất 15 câu nhắc, ít nhất 3 câu Trung tính (nếu có), phần còn lại ngẫu nhiên. Danh sách câu: `reports/llm/sample_ids.csv`. Vì cố ý lấy thêm khía cạnh hiếm, phân bố mẫu khác toàn tập test, nên **số đo dưới đây chỉ dùng để so 3 mô hình với nhau trên cùng mẫu, không so với số trên toàn bộ 2.224 câu test** (PhoBERT 0,643; SVM 0,620).

| Khía cạnh | Câu nhắc (mẫu) | % mẫu | Câu nhắc (test) | % test | Trung tính (mẫu) |
|---|---|---|---|---|---|
| SCREEN (Màn hình) | 30 | 15% | 269 | 12% | 3 |
| CAMERA (Camera) | 66 | 33% | 588 | 26% | 9 |
| FEATURES (Tính năng) | 62 | 31% | 711 | 32% | 3 |
| BATTERY (Pin) | 91 | 46% | 1.014 | 46% | 5 |
| PERFORMANCE (Hiệu năng) | 113 | 56% | 1.172 | 53% | 10 |
| STORAGE (Bộ nhớ) | 16 | 8% | 27 | 1% | 3 |
| DESIGN (Thiết kế) | 44 | 22% | 398 | 18% | 3 |
| PRICE (Giá) | 52 | 26% | 569 | 26% | 28 |
| GENERAL (Tổng thể) | 130 | 65% | 1.381 | 62% | 14 |
| SER&ACC (Dịch vụ & phụ kiện) | 41 | 20% | 593 | 27% | 3 |
| (không khía cạnh nào) | 2 | 1% | 37 | 2% | 0 |

### Kết quả trên 200 câu

| Độ đo | LLM zero-shot | PhoBERT | TF-IDF + SVM |
|---|---|---|---|
| **Macro-F1 4 lớp** (độ đo chính) | **0,704** | 0,649 | 0,572 |
| F1 phát hiện khía cạnh (micro) | 0,882 | **0,903** | 0,830 |
| F1 phát hiện khía cạnh (macro) | **0,862** | 0,826 | 0,794 |
| F1 cảm xúc (micro) | 0,771 | **0,809** | 0,695 |
| F1 cảm xúc (macro) | **0,632** | 0,551 | 0,461 |
| Đúng cả 10 khía cạnh | 0,310 | **0,430** | 0,230 |

F1 4 lớp theo khía cạnh:

| Khía cạnh | Câu nhắc | LLM | PhoBERT | SVM |
|---|---|---|---|---|
| SCREEN (Màn hình) | 30 | 0,648 | 0,656 | 0,592 |
| CAMERA (Camera) | 66 | 0,896 | 0,791 | 0,744 |
| FEATURES (Tính năng) | 62 | 0,743 | 0,571 | 0,523 |
| BATTERY (Pin) | 91 | 0,741 | 0,701 | 0,707 |
| PERFORMANCE (Hiệu năng) | 113 | 0,683 | 0,657 | 0,557 |
| STORAGE (Bộ nhớ) | 16 | 0,754 | 0,296 | 0,349 |
| DESIGN (Thiết kế) | 44 | 0,727 | 0,578 | 0,464 |
| PRICE (Giá) | 52 | 0,567 | 0,844 | 0,634 |
| GENERAL (Tổng thể) | 130 | 0,641 | 0,795 | 0,585 |
| SER&ACC (Dịch vụ & phụ kiện) | 41 | 0,638 | 0,600 | 0,567 |

### Thời gian và chi phí

| | LLM (Gemini API) | PhoBERT (CPU máy cá nhân) | SVM (CPU) |
|---|---|---|---|
| Thời gian TB mỗi câu | 5,29 giây | 79 ms | 10,5 ms |
| Trung vị / P90 / lớn nhất | 1,26 / 14,7 / 93,0 giây | 70 / 110 / 257 ms | 9,6 / 15,2 / 30,8 ms |
| Chi phí 200 câu | 0 USD (bản miễn phí); bản trả phí khoảng 0,0711 USD | 0 (chạy trên máy) | 0 |
| Quy đổi 1.000 review | khoảng 0,355 USD (trả phí) | 0 | 0 |

- Token: vào 103.112, ra 16.062, suy nghĩ (thinking) 0; TB mỗi câu 516 vào, 80 ra (gồm thinking). Mô hình không dùng thinking ở cấu hình mặc định.
- Giá bản trả phí của `gemini-3.5-flash-lite` tra ngày 08/12/2026: 0,30 USD / 1 triệu token vào, 2,50 USD / 1 triệu token ra (token thinking tính như token ra).
- Thời gian LLM là thời gian một lần gọi API (mạng + máy chủ), chưa tính khoảng chờ 6,5 giây giữa hai lần gọi để không vượt giới hạn số lần gọi mỗi phút của bản miễn phí. Với giới hạn đó, 1.000 review mất ít nhất khoảng 108 phút; PhoBERT trên CPU mất khoảng 39 giây (`inference.py --benchmark --no-topic`).
- Phản hồi JSON lỗi hoặc thiếu khóa: 0/200 câu (tính là không có khía cạnh nào). Số câu phải gọi lại vì lỗi 429/máy chủ: 38.
- PhoBERT chạy lại trên máy khớp dự đoán lúc chấm trên Kaggle: 100%.
- Bản miễn phí: Google có thể dùng nội dung gửi lên để cải thiện sản phẩm; chỉ gửi câu của UIT-ViSFD (dữ liệu công khai). LLM không được đưa vào ứng dụng.
- Dự đoán từng câu: `reports/llm/llm_predictions.csv`; F1 theo khía cạnh: `reports/llm/llm_per_aspect.csv`.

### Phân tích lỗi

| | LLM | PhoBERT | SVM |
|---|---|---|---|
| Precision phát hiện khía cạnh | 0,829 | 0,906 | 0,876 |
| Recall phát hiện khía cạnh | 0,943 | 0,899 | 0,789 |
| Số lượt khía cạnh dự đoán (thật: 645) | 733 | 640 | 581 |
| F1 lớp Khen / Trung tính / Chê (gộp 10 khía cạnh) | 0,851 / 0,314 / 0,753 | 0,874 / 0,545 / 0,775 | 0,777 / 0,390 / 0,641 |
| PRICE Trung tính (28 câu) bị đoán thành Khen | 24 | 0 | 2 |
| GENERAL gán thừa (câu không nhắc mà dự đoán có) | 34 | 11 | 19 |

Nhận xét:
- Theo độ đo chính (Macro-F1 4 lớp, trung bình 10 khía cạnh), LLM cao nhất. Độ đo này chia đều cho từng khía cạnh và từng lớp, nên khía cạnh hiếm có trọng số lớn: LLM vượt xa ở STORAGE (0,754 so với PhoBERT 0,296), khía cạnh mà PhoBERT gần như không học được vì ViSFD chỉ có 132 câu STORAGE.
- Ở các độ đo tính trên từng lượt (micro) và đúng cả câu, PhoBERT tốt hơn. LLM nhận ra nhiều khía cạnh hơn (recall 0,943) nhưng gán thừa nhiều (precision 0,829; 733 lượt dự đoán so với 645 lượt thật), nhất là GENERAL (34 câu).
- LLM yếu nhất ở lớp Trung tính, vì không biết quy ước gán nhãn của ViSFD: ở PRICE, 24/28 câu Trung tính bị LLM đoán là Khen. Phần lớn các câu này có cụm "tốt/ngon trong tầm giá", "tốt so với tầm giá": ViSFD coi đó là nhắc giá một cách trung tính (khen máy, không khen giá), còn LLM hiểu là khen giá. PhoBERT học được quy ước này từ dữ liệu huấn luyện. Đây là giới hạn của zero-shot: thêm vài ví dụ (few-shot) hoặc mô tả quy ước vào prompt có thể cải thiện.
- Kết luận cho hệ thống: LLM zero-shot cho độ chính xác cùng mức với PhoBERT mà không cần dữ liệu huấn luyện, nhưng chậm hơn khoảng 18 lần (trung vị), phụ thuộc mạng và hạn mức của bản miễn phí (nhiều lỗi 503 khi máy chủ quá tải), và tốn phí khi dùng nhiều. PhoBERT vẫn phù hợp hơn để chạy trong hệ thống; LLM có thể dùng để gán nhãn nháp cho khía cạnh hiếm hoặc dữ liệu mới (hướng phát triển).
<!-- ABSA_LLM_END -->

<!-- DEPLOY_START -->
## Triển khai bản demo trực tuyến (cải tiến b, 9/12/2026)

**Nền tảng:** Streamlit Community Cloud (miễn phí), app từ repo GitHub riêng tư, chỉ người được mời mới xem được.
Không dùng Hugging Face Spaces vì ứng dụng Streamlit/Docker trên Spaces nay cần gói trả phí (PRO 9 USD/tháng).

**Cách đưa mô hình lên máy chủ:** mô hình và dữ liệu mẫu không có trên GitHub; lần khởi động đầu, ứng dụng tải từ
repo mô hình riêng tư trên Hugging Face Hub (`src/remote_assets.py`, bật bằng `REMOTE_ASSETS=1`).

| Tài nguyên tải về | Dung lượng |
|---|---|
| PhoBERT ABSA (`models/phobert-absa/`) | 517 MB |
| BERTopic K = 10 (`models/bertopic/`, không gồm embedding) | 0,35 MB |
| CSDL dữ liệu mẫu (`data/app.db`: 3.522 review, 82 sản phẩm, 5.887 lượt nhắc khía cạnh) | 1,5 MB |
| Embedding `bkai-foundation-models/vietnamese-bi-encoder` (công khai, tải khi nạp BERTopic) | khoảng 540 MB |

**Bộ nhớ của ứng dụng (đo trên máy local, một tiến trình Python):**

| Giai đoạn | RAM |
|---|---|
| torch + streamlit | 232 MB |
| + PhoBERT | 1.033 MB |
| + BERTopic và mô hình embedding | 1.745 MB |
| Sau khi phân tích 200 review | 1.761 MB (đỉnh 1.783 MB) |

Giới hạn của Streamlit Community Cloud (trang Status, số gần đúng): RAM tối đa khoảng 2,7 GB, CPU tối đa 2 nhân;
ứng dụng không có truy cập trong 12 giờ sẽ ngủ.

**Kiểm tra trước khi deploy (máy local):**
- Bản sao code không có `data/`, `models/` tải đủ tài nguyên từ Hub trong khoảng 30 giây; mã băm trùng với máy local.
- 5 trang chạy bằng mô hình tải về (Streamlit AppTest), ví dụ ở trang Phân tích nhanh cho cùng kết quả như máy local.
- Server Streamlit thật chỉ có `.streamlit/secrets.toml` (như trên Streamlit Cloud) tự tải tài nguyên khi mở trang, log không lỗi.
- Thư viện cho Linux (`app/requirements.txt`, Python 3.12) đều có bản wheel cài sẵn.

**Kết quả trên máy chủ (9/12/2026):** bản demo chạy tại https://review-absa-data.streamlit.app/ (Python 3.12, deploy từ nhánh `main`).
- Truy cập khi chưa đăng nhập bị chuyển hướng (HTTP 303) sang trang đăng nhập của Streamlit: chỉ người được mời xem được.
- Người dùng (đã đăng nhập) kiểm tra: Trang chủ hiện đúng 3.522 review, 82 sản phẩm, 5.887 lượt nhắc khía cạnh và dòng "Bản demo trực tuyến"; ví dụ đầu ở trang Phân tích nhanh cho Camera – Chê, Pin – Khen, Giá – Khen (chưa chắc), giống máy local; Dashboard và So sánh hiển thị biểu đồ; log máy chủ không có lỗi và không vượt giới hạn tài nguyên.

**Giới hạn của bản demo:** SQLite trên máy chủ không bền (dữ liệu tải lên mất khi ứng dụng khởi động lại hoặc ngủ);
lần mở đầu sau khi ngủ phải chờ tải lại mô hình; CPU dùng chung nên chậm hơn máy local.
<!-- DEPLOY_END -->

<!-- TOPIC_NMF_START -->
## Mô hình chủ đề: bổ sung NMF (cải tiến d)

Cùng cách chấm như mục "Mô hình chủ đề" ở trên: 8,823 review (còn ít nhất 2 từ sau khi bỏ stopword, trên 9,111), cột `text_topic` (`src/preprocess.py` 1.0), cùng dictionary, top 10 từ mỗi chủ đề. Số BERTopic và LDA lấy từ `reports/topic_k_grid.csv` (không huấn luyện lại); kiểm tra: chấm lại từ khóa BERTopic K = 10 ra c_v 0.6241, khớp số đã lưu. Tạo bằng `python src/topic_nmf.py --write`.

Cấu hình NMF (scikit-learn): TF-IDF 8,823 review × 1,591 từ (bỏ từ có mặt ở < 5 review hoặc > 50% review, giống bộ lọc của LDA); `init="nndsvda"` (tất định), `random_state=42`, `max_iter=1000`; mất mát Frobenius cho cả dải K, thêm một lần KL divergence (`solver="mu"`) ở K = 10. Chủ đề của một review = chủ đề có trọng số lớn nhất trong W.

### So sánh ba mô hình ở K = 10

| Mô hình | c_v | NPMI | Diversity |
|---|---|---|---|
| BERTopic | 0.6241 | 0.0826 | 0.812 |
| LDA | 0.5905 | 0.0389 | 0.760 |
| NMF (Frobenius) | 0.5934 | 0.0800 | 0.750 |
| NMF (KL divergence) | 0.6058 | 0.0662 | 0.900 |

### Quét số chủ đề K (NMF, Frobenius)

| K | c_v | NPMI | Diversity | Chủ đề lớn nhất (% review) | Thời gian huấn luyện (giây) |
|---|---|---|---|---|---|
| 5 | 0.6443 | 0.1029 | 0.920 | 44% | 0.2 |
| 8 | 0.6124 | 0.0855 | 0.787 | 31% | 0.2 |
| 10 | 0.5934 | 0.0800 | 0.750 | 19% | 0.2 |
| 12 | 0.5689 | 0.0677 | 0.717 | 16% | 0.6 |
| 15 | 0.5606 | 0.0538 | 0.693 | 13% | 0.2 |
| 20 | 0.5497 | 0.0310 | 0.640 | 11% | 0.8 |
| 25 | 0.5401 | 0.0186 | 0.644 | 11% | 1.0 |
| 30 | 0.5263 | 0.0067 | 0.600 | 9% | 1.8 |

K có c_v cao nhất của NMF: **K = 5** (c_v 0.6443, NPMI 0.1029). Hình: `reports/figures/topic_coherence_k_3models.png` (ba mô hình, ba độ đo theo K).

### Từ khóa NMF ở K = 10 (Frobenius)

| Chủ đề | Số review | Từ khóa |
|---|---|---|
| 0 | 330 | tốt, sử_dụng, chất_lượng, hàng, sài, xài, phục_vụ, âm_thanh, cáp, nhanh |
| 1 | 892 | sạc, nhanh, dây, cục, chậm, đầy, cáp, lần, nóng, dự_phòng |
| 2 | 1,358 | nghe, tai, bên, kết_nối, âm_thanh, nhạc, phải, nhỏ, trái, đeo |
| 3 | 1,669 | mua, tháng, đổi, bảo_hành, ngày, điện_thoại, về, hàng, lỗi, bên |
| 4 | 617 | nhân_viên, nhiệt_tình, tư_vấn, hàng, phục_vụ, chu_đáo, thân_thiện, giao, vui_vẻ, dễ_thương |
| 5 | 593 | sản_phẩm, hài_lòng, chất_lượng, tuyệt_vời, đẹp, giao, về, ưng_ý, giới_thiệu, khác |
| 6 | 687 | dùng, thấy, tháng, ổn, thời_gian, hiện_tại, biết, hỏng, ổn_định, vấn_đề |
| 7 | 769 | pin, hết, nhanh, tụt, trâu, ngày, đầy, sài, tuột, mau |
| 8 | 1,191 | máy, đẹp, nóng, mượt, sài, lỗi, sử_dụng, màn_hình, đơ, chụp |
| 9 | 699 | ổn, giá, xài, tầm, thấy, tạm, rẻ, đẹp, âm_thanh, tiền |

18 review không được gán chủ đề vì mọi từ của chúng đều bị bộ lọc TF-IDF loại (W toàn 0); tổng số review trong bảng là 8,805.

**Nhận xét.** Ở cùng K = 10, BERTopic vẫn cao nhất ở cả ba độ đo (c_v 0,624; NPMI 0,083; diversity 0,812). NMF (Frobenius) đứng thứ hai về c_v (0,593) và NPMI (0,080), gần BERTopic hơn LDA nhiều về NPMI (LDA 0,039), nhưng diversity thấp nhất (0,750): các từ chung như "âm_thanh", "sài", "hàng", "về" lặp lại ở nhiều chủ đề. NMF với KL divergence đổi lại diversity cao nhất (0,900), c_v 0,606 nhưng NPMI giảm (0,066). Giống LDA, NMF đạt c_v và NPMI cao nhất ở K = 5 (c_v 0,644, cao hơn mọi mô hình ở mọi K trong dải quét), và cả ba độ đo giảm dần khi K tăng (diversity còn 0,600 ở K = 30). Như đã nói ở mục trên, 5 chủ đề quá thô cho người bán, nên so sánh chính đặt ở K = 10.

Về từ khóa ở K = 10: NMF tách rõ các nhóm tai nghe (2), nhân viên/phục vụ (4), pin (7), sạc/cáp (1), bảo hành/đổi trả (3), và có riêng một chủ đề giá (9: "giá, tầm, rẻ, tiền"), điều BERTopic gộp vào "Đánh giá chung: chất lượng, giá". Điểm yếu: chủ đề 0 trộn lời khen chung với "cáp", "âm_thanh"; chủ đề 6 chỉ gồm từ chỉ thời gian sử dụng ("dùng, thấy, tháng, hiện_tại"); chủ đề 8 gộp khen máy ("đẹp, mượt") với lỗi máy ("nóng, lỗi, đơ"), trong khi BERTopic tách thành "Trải nghiệm máy" và "Lỗi máy"; và không có chủ đề âm thanh riêng. NMF rất nhanh (huấn luyện dưới 2 giây mỗi K trên CPU, không cần mô hình embedding), nên là đối chứng mạnh và rẻ; hệ thống vẫn dùng BERTopic K = 10. NMF không đưa vào ứng dụng.
<!-- TOPIC_NMF_END -->
