# PhoBERT ABSA (UIT-ViSFD) — kết quả từ Kaggle

- Mô hình: `vinai/phobert-base` fine-tune đa nhiệm (10 khía cạnh × 4 lớp), phiên bản `phobert-absa-20261207-ep9`.
- Tiền xử lý: `preprocess()` phiên bản 1.0, tách từ sẵn trên máy cá nhân.
- Siêu tham số: lr 3e-05, batch 32, max_len 256, tối đa 10 epoch
  (dừng sớm sau 3 epoch không tăng), warmup 0.1, weight decay 0.01,
  class_weight None, seed 42, fp16 True.
- Checkpoint chọn theo Macro-F1 4 lớp trên dev: **epoch 9** (dev 0.6427).
- Thiết bị: Tesla T4. Thời gian huấn luyện 8:25, tổng notebook 8:45.
- Thư viện: python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2, tokenizers 0.23.3, numpy 2.1.3, pandas 2.3.3, scikit-learn 1.6.1, cuda 13.0.

## Kết quả trên tập test (2,224 câu)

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

## So sánh với TF-IDF + SVM (cùng `evaluate()`, cùng tập test)

| Độ đo (test) | TF-IDF + SVM | PhoBERT | Chênh lệch |
|---|---|---|---|
| Macro-F1 4 lớp (TB 10 khía cạnh) | 0.6195 | 0.6429 | +0.0234 |
| F1 phát hiện khía cạnh (micro) | 0.8510 | 0.9075 | +0.0565 |
| F1 phát hiện khía cạnh (macro) | 0.8095 | 0.8182 | +0.0087 |
| F1 cảm xúc theo khía cạnh (micro) | 0.7335 | 0.8159 | +0.0824 |
| F1 cảm xúc theo khía cạnh (macro) | 0.5182 | 0.5409 | +0.0227 |
| Đúng cả 10 khía cạnh | 0.3049 | 0.4510 | +0.1461 |

Trên tập dev: Macro-F1 4 lớp 0.6427, F1 phát hiện (micro) 0.9103, F1 cảm xúc (micro) 0.8176.

## Log huấn luyện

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

## Dự đoán cho 3,522 review điện thoại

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
