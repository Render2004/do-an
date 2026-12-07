# Hướng dẫn chạy `phobert_absa.ipynb` trên Kaggle

## 1. Chuẩn bị trên máy (đã làm 7/12; chạy lại nếu sửa `src/preprocess.py` hoặc dữ liệu)

```
python src/prepare_kaggle.py
```

Lệnh này tạo `kaggle_upload/` gồm 6 file: `visfd_seg.csv`, `phone_reviews_seg.csv`, `label_config.json`,
`evaluate.py`, `preprocess.py`, `manifest.json`. Văn bản đã được tách từ sẵn, nên trên Kaggle **không cần cài underthesea**.

## 2. Tạo Dataset trên Kaggle

1. kaggle.com → **Datasets** → **New Dataset**.
2. Kéo thả **cả 6 file** trong `kaggle_upload/` (thả từng file, không cần nén).
3. Đặt tên, ví dụ `absa-visfd-seg`, để **Private** → **Create**.

Nếu sau này tạo lại dữ liệu: mở dataset → **New Version** → thay file.

## 3. Tạo notebook

1. **Code** → **New Notebook** → **File** → **Import Notebook** → chọn `notebooks/phobert_absa.ipynb`.
2. Cột bên phải:
   - **Input** → **+ Add Input** → **Your Work / Datasets** → chọn `absa-visfd-seg`.
   - **Session options** → **Accelerator**: **GPU T4 x2** (code chỉ dùng 1 GPU).
   - **Internet**: **On** (để tải `vinai/phobert-base`). Nếu không bật được: tài khoản cần xác minh số điện thoại (Settings → Phone verification).
3. Không cần `pip install` gì thêm.

## 4. Chạy

- Cách nên dùng: **Save Version** → **Save & Run All (Commit)** → **Save**. Notebook chạy nền, có thể đóng tab.
  Xem tiến độ ở trang notebook → **Versions** → bấm vào lần chạy → **Logs**.
- Hoặc bấm **Run All** để xem trực tiếp (phiên tương tác có thể bị ngắt nếu để yên lâu).
- Thời gian dự kiến: **20–40 phút**. Mỗi 50 bước notebook in loss, thời gian đã chạy và thời gian còn lại của epoch; cuối mỗi epoch in Macro-F1 trên dev.

Cell cuối in Macro-F1 4 lớp trên test của PhoBERT cạnh SVM (0,6195). Cell `!pip show` ở đầu in phiên bản `transformers`, `torch`, `tokenizers`: ghi lại các phiên bản này (cũng có trong `results/versions.json`).

## 5. Tải về và đặt vào dự án

Trang notebook → **Output** (hoặc Version → Output) → tải **`phobert_absa_output.zip`** (khoảng 450 MB).

Giải nén (PowerShell, ở thư mục gốc dự án):

```powershell
Expand-Archive phobert_absa_output.zip -DestinationPath tmp_phobert
Move-Item tmp_phobert\phobert-absa models\phobert-absa
Move-Item tmp_phobert\predictions_absa.csv data\processed\predictions_absa.csv
Move-Item tmp_phobert\results reports\phobert
Remove-Item tmp_phobert
```

Trong zip có:

| Đường dẫn | Nội dung |
|---|---|
| `phobert-absa/` | `model.safetensors`, `config.json` (có `id2label` 40 nhãn `KHÍA_CẠNH#lớp`), tokenizer, `label_config.json` (thứ tự khía cạnh/lớp, `preprocess_version`, `max_len`, siêu tham số, phiên bản thư viện) |
| `predictions_absa.csv` | 3.522 review điện thoại: 10 cột lớp (0–3), 10 cột `conf_<khía cạnh>`, `aspects_pred`, `n_aspects`, `model_version` |
| `results/phobert_results.md` | Bảng kết quả test, so sánh với SVM, log huấn luyện: dán vào `reports/results.md` |
| `results/phobert_confusion_test.png` | Ma trận nhầm lẫn (chép sang `reports/figures/`) |
| `results/*.csv`, `*.json` | F1 theo khía cạnh (dev/test), độ đo tổng, log từng epoch, dự đoán từng câu test |

Kiểm tra nạp trên máy:

```python
import sys; sys.path.insert(0, "src")
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from preprocess import preprocess
tok = AutoTokenizer.from_pretrained("models/phobert-absa")
m = AutoModelForSequenceClassification.from_pretrained("models/phobert-absa").eval()
enc = tok(preprocess("Pin trâu nhưng camera chụp đêm hơi mờ"), truncation=True, max_length=256, return_tensors="pt")
print(m(**enc).logits.view(-1, 10, 4).argmax(-1))   # thứ tự khía cạnh và lớp theo label_config.json
```

Sau đó so phiên bản `transformers` trong `results/versions.json` với `requirements.txt` (máy hiện dùng 5.26.0) và chỉnh cho khớp.

## 6. Lỗi thường gặp

| Thông báo | Cách xử lý |
|---|---|
| `Chưa bật GPU` | Accelerator → GPU T4 x2, rồi chạy lại từ đầu |
| `Không thấy dataset` | Chưa Add Input, hoặc dataset thiếu `visfd_seg.csv` / `label_config.json` |
| Lỗi tải `vinai/phobert-base` | Internet chưa bật |
| `CUDA out of memory` | Ở cell Cấu hình, đổi `batch_size` thành 16 |
| Macro-F1 thấp hơn SVM | Thử `"class_weight": "sqrt"` ở cell Cấu hình (tăng trọng số lớp hiếm như Trung tính), chạy lại và chọn theo dev |
