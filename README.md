# Đồ án tốt nghiệp: Hệ thống phân tích chủ đề và cảm xúc theo khía cạnh từ đánh giá sản phẩm tiếng Việt

> Tài liệu dự án: trạng thái, dữ liệu, mô hình, hệ thống, kiểm thử, báo cáo, các quyết định đã chốt và việc còn lại. Cập nhật 20/12/2026.

## 0. Trạng thái hiện tại và bắt đầu nhanh (cập nhật 19/12/2026)

- **Phần lõi (mô hình + hệ thống) đã XONG và chạy ổn định.** Đánh dấu bằng tag git **`v1.0-core`** (điểm quay lại an toàn).
  - Mô hình: LDA, BERTopic (K = 10), TF-IDF + SVM, PhoBERT ABSA (test Macro-F1 4 lớp 0,643). Kết quả ở `reports/results.md`.
  - Hệ thống Streamlit + SQLite đủ 5 trang: Trang chủ, Phân tích nhanh, Tải dữ liệu, Dashboard, So sánh.
  - Kiểm thử ứng dụng: 62 ca, đều đạt (`reports/test_cases.md`, gồm 7 ca Trang chủ thêm 9/12). Ngoài ra có các script kiểm thử riêng cho cải tiến: `test_llm_zero_shot.py` (19 ca), `test_remote_assets.py` (7 ca khi chạy thường, 13 ca khi thêm `--online`), `test_home_page.py` (15 ca), `test_topic_nmf.py` (12 ca). Lần chạy lại toàn bộ gần nhất: 10/12, sau cải tiến (d), tất cả đạt.
  - Hình mô tả dữ liệu: `reports/figures/thong_ke_du_lieu.png`.
- **Cập nhật 19/12/2026 (ưu tiên đọc mục này):** người dùng quyết định **tạm bỏ qua cải tiến (e)** để làm báo cáo, và đã gửi mẫu của khoa: "Hướng dẫn Báo cáo ĐATN Định hướng KN ĐMST năm 2026" (Trường ĐH CNTT&TT Việt – Hàn), **làm theo phần I** (cấu trúc cho Khoa KHMT; phần II là cho khoa Kinh tế số, không dùng). Bản nháp đầy đủ (54 trang, đủ 5 chương + tóm tắt + tài liệu tham khảo + phụ lục, đúng giới hạn trang của mẫu) viết trên nhánh `docs/bao-cao`, đã merge vào `main`: `report/BaoCao_DATN.docx`. **Chưa có PDF** (xuất PDF qua Word COM bị treo trên máy này; người dùng xuất tay trong Word). Cách tạo lại, số trang, việc người dùng còn phải làm: **mục 12.4**.
  - Trước 19/12 báo cáo tạm hoãn chờ mẫu của khoa (8/12–18/12); trong thời gian đó làm cải tiến (a)–(d).
  - Ảnh chụp app: có 5 ảnh `reports/figures/app_*.png` chụp ngày 8/12 (có trên git). Báo cáo dùng 4 ảnh: `app_phan_tich_nhanh`, `app_tai_du_lieu`, `app_dashboard`, `app_so_sanh`. `app_trang_chu.png` chụp Trang chủ **cũ** (trước cải tiến c) nên **không đưa vào báo cáo**; muốn thêm ảnh Trang chủ thì phải chụp tay lại (Chrome headless chỉ ra ảnh trắng). Các trang khác không đổi giao diện trên máy local kể từ 8/12.
- **Cải tiến tùy chọn (mục 13):** đã xong 4/5 mục, mục (e) tạm bỏ qua:
  - (a) So sánh PhoBERT với Gemini zero-shot (8/12).
  - (b) Bản demo trực tuyến trên Streamlit Community Cloud (9/12; người dùng đã kiểm tra).
  - (c) Nâng cấp Trang chủ (9/12; người dùng đã xem trên bản demo ngày 10/12 và xác nhận mọi thứ ổn).
  - (d) NMF bổ sung vào so sánh mô hình chủ đề (10/12; không đổi ứng dụng).
  - **(e) Đăng nhập đơn giản: TẠM BỎ QUA** (người dùng quyết định 19/12, để dồn thời gian cho báo cáo). Ngày 19/12 đã lập kế hoạch cho (e) (ghi ở mục 13.2 e) nhưng chưa viết dòng code nào. Chỉ làm lại nếu người dùng yêu cầu; khi đó vẫn phải nêu kế hoạch và chờ đồng ý (mục 13.0, 13.1).
- **Trạng thái git 20/12 (viết lại lịch sử):** toàn bộ lịch sử git (8 nhánh + tag `v1.0-core`) đã được viết lại bằng `git filter-branch` rồi force-push: bỏ các dòng đồng tác giả trong commit; bỏ `report/` và các tệp cấu hình chỉ dùng trên máy (xem `.gitignore`) khỏi mọi commit. **Mọi mã commit đều đổi**; các mã nhắc trong file này đã được đổi sang mã mới. Nội dung code, dữ liệu kết quả và `app/requirements.txt` không đổi, nên bản demo chỉ deploy lại chứ không đổi hành vi; repo Hugging Face không bị động tới. Các mục này **chỉ còn trên máy** (đã thêm vào `.gitignore`), bản sao lưu ở `D:\do-an-backup\` (`do-an-mirror-20261220.git`: lịch sử git trước khi viết lại; `local-only-20261220\`: bản chép các mục này). Tài liệu dự án trên git là file này (`README.md`). Máy khác đã clone repo phải clone lại. Từ 20/12 commit không thêm dòng đồng tác giả.
- **Trạng thái git 19/12:** báo cáo làm trên nhánh `docs/bao-cao` (tách từ `main` tại `81140f5`), đã merge vào `main` và push; nhánh `docs/bao-cao` giữ trên `origin`. Merge này chỉ thêm `report/` (đã bỏ khỏi lịch sử git ngày 20/12), sửa tài liệu dự án, `requirements.txt` (thêm `python-docx`, `lxml`, chỉ dùng để tạo báo cáo) và `.gitignore` (bỏ qua file khóa `~$*` của Word); **không đổi ứng dụng**, nên bản demo tự deploy lại nhưng không đổi gì.
- **Trạng thái git cuối phiên 10/12:** nhánh `main` sạch, đã push. Commit merge gần nhất của cải tiến: `9eaec8a` (merge `feat/nmf`); trước đó `6db2b28` (merge `feat/home-page`). Bản cập nhật tài liệu dự án lúc đó nằm trên nhánh `docs/handoff-1012`, đã merge vào `main`. Các nhánh cải tiến đã merge vẫn được giữ trên `origin` để tra lại: `feat/llm-zero-shot`, `feat/deploy-cloud`, `feat/home-page`, `feat/nmf`, `docs/deploy-verified`. Tag `v1.0-core` là bản lõi trước mọi cải tiến.
- **Bản demo trực tuyến (đang chạy):** https://review-absa-data.streamlit.app/ (Streamlit Community Cloud, **riêng tư**: chỉ người được mời qua email mới xem được; người lạ bị chuyển sang trang đăng nhập). Deploy từ nhánh `main`, file `app/Home.py`, Python 3.12. Mô hình + CSDL mẫu tải từ repo Hugging Face riêng tư `Rustle04/do-an-demo-assets`. Chi tiết: mục 13.2 (b), `deploy/HUONG_DAN_DEPLOY.md`.
  - **Lưu ý:** mỗi lần push lên `main`, Streamlit Cloud **tự cập nhật bản demo**. Vì vậy chỉ merge vào `main` khi đã kiểm thử xong (mục 13.1). Thêm thư viện mới thì phải thêm vào **cả** `app/requirements.txt` (bản Linux cho máy chủ), không chỉ `requirements.txt` ở gốc.
- **Repo GitHub:** https://github.com/Render2004/do-an (riêng tư; remote `origin`, nhánh chính `main`).
  - Git **không chứa** `data/`, `models/`, `kaggle_upload/`, `.venv/`, `.env` (xem `.gitignore`). Máy này (`D:\do-an`) có đủ.
  - Máy mới phải chép `data/` và `models/` từ máy này; mô hình PhoBERT cũng tải lại được từ Output notebook Kaggle (mục 5). Lần nạp BERTopic đầu tiên cần mạng để tải embedding khoảng 540 MB.

**Chạy ứng dụng** (PowerShell, từ thư mục gốc):
```powershell
.venv\Scripts\activate
$env:PYTHONIOENCODING="utf-8"
streamlit run app/Home.py
```
Lần đầu mở trang Phân tích nhanh (hoặc bấm Phân tích ở trang Tải dữ liệu) mất khoảng 11 giây để nạp mô hình. Chế độ mô hình giả: `$env:ABSA_MOCK="1"`.

**Chạy kiểm thử** (cùng môi trường như trên; script in kết quả ra màn hình, không dùng pytest; mô tả chi tiết ở `tests/README.md`):
```powershell
python tests/test_upload_utils.py              # đọc file tải lên (nhanh)
python tests/test_db.py $env:TEMP\test_app.db  # CSDL trên file tạm (nhanh)
python tests/verify_inference.py               # PhoBERT local khớp Kaggle 100%, chủ đề khoảng 85% (khoảng 1 phút)
python tests/test_quick_page.py                # trang Phân tích nhanh + Trang chủ (AppTest)
python tests/test_pages.py                     # Tải dữ liệu (mô hình thật) → Dashboard → xóa bộ thử
python tests/test_upload_save.py               # Tải dữ liệu: file lớn, trùng tên, ghi đè (MOCK); in "KẾT QUẢ: ĐẠT"
python tests/test_compare_page.py              # trang So sánh + Dashboard; in "KẾT QUẢ: ĐẠT"
python tests/test_llm_zero_shot.py             # cải tiến (a), không gọi API; in "KẾT QUẢ: ĐẠT"
python tests/test_remote_assets.py             # cải tiến (b), không cần mạng (thêm --online: tải thật từ HF, khoảng 3 phút)
python tests/test_home_page.py                 # cải tiến (c), Trang chủ (AppTest); in "KẾT QUẢ: ĐẠT"
python tests/test_topic_nmf.py                 # cải tiến (d), NMF (khoảng 10 giây; cần đã chạy src/topic_nmf.py --write); in "KẾT QUẢ: ĐẠT"
python src/inference.py --benchmark --n 1000   # đo thời gian (thêm --no-topic để đo riêng ABSA)
```
- Đạt khi: không có `exceptions=[...]` khác rỗng; `test_upload_save.py`, `test_compare_page.py`, `test_llm_zero_shot.py`, `test_remote_assets.py`, `test_home_page.py` và `test_topic_nmf.py` in "KẾT QUẢ: ĐẠT"; `verify_inference.py` in "ABSA khớp predictions_absa.csv: 100.0%".
- `test_pages.py` và `test_upload_save.py` ghi vào `data/app.db` thật rồi tự xóa bộ thử. Sau khi chạy, `python -c "import sys; sys.path.insert(0,'src'); import db; print(db.stats(db.connect())['sources'])"` phải chỉ còn `{'tgdd_mau': 3522}`.
- Một số script dùng đường dẫn tuyệt đối `D:/do-an/...`; chuyển máy thì sửa lại.

## 1. Thông tin chung

- **Tên đề tài:** Xây dựng hệ thống phân tích chủ đề và cảm xúc theo khía cạnh từ đánh giá sản phẩm tiếng Việt
  (Building an aspect-based topic and sentiment analysis system for Vietnamese product reviews)
  - Tên đã đăng ký: "Phân tích chủ đề và cảm xúc theo khía cạnh từ đánh giá sản phẩm tiếng Việt". Muốn đổi sang bản có "Xây dựng hệ thống" thì phải hỏi thầy hướng dẫn.
- **Ngành:** Khoa học dữ liệu và Trí tuệ nhân tạo, Khoa KHMT.
- **Định hướng:** Khởi nghiệp và đổi mới sáng tạo. Báo cáo phải đạt tiêu chuẩn Dự án Khởi nghiệp và đổi mới sáng tạo: có sản phẩm chạy được, cộng phần thị trường, khách hàng, mô hình kinh doanh.
- **Hạn nộp:** 20/12/2026. Lúc lập kế hoạch (7/12) còn 13 ngày, nên chỉ giữ phần lõi. Tính từ 10/12 còn 10 ngày.
- **Tiến độ (cập nhật 19/12/2026):** phần lõi xong (tag `v1.0-core`, mục 0). Cải tiến (a), (b), (c), (d) xong; (e) tạm bỏ qua; bản demo trực tuyến đang chạy. Bản nháp báo cáo đầy đủ theo mẫu của khoa đã xong 19/12 (mục 12.4). Việc còn lại trước hạn nộp 20/12: người dùng điền thông tin trang bìa, đọc duyệt, xuất PDF; slide (chưa làm). Chi tiết từng việc đã làm: mục 12.

## 2. Phạm vi đã chốt (bản rút gọn cho 13 ngày)

**Giữ lại (bắt buộc):**
1. Mô hình chủ đề: LDA (đối chứng) và BERTopic (chính) trên dữ liệu đã crawl.
2. ABSA: TF-IDF + SVM (đối chứng) và PhoBERT fine-tune (chính), huấn luyện trên UIT-ViSFD, sau đó áp dụng lên review điện thoại đã crawl.
3. Hệ thống web (Streamlit + SQLite) chạy được trọn vẹn để demo. Chi tiết ở mục 6.
4. Báo cáo, có các chương khởi nghiệp.

**Chỉ làm nếu còn thời gian:** các cải tiến tùy chọn ở mục 13 (LLM zero-shot, bản demo trực tuyến, Trang chủ, NMF, đăng nhập). Đến 10/12 đã xong 4 mục đầu; còn đăng nhập.

**Đã cắt, ghi vào mục Hạn chế và Hướng phát triển:** tự gán nhãn tập kiểm thử mới, thí nghiệm độ lệch miền, kiểm thử chéo với Shopee, thử nghiệm với shop thật, phân tích xu hướng theo thời gian (dữ liệu không có ngày đăng, xem mục 3).

## 3. Dữ liệu

### 3.1. Dữ liệu tự crawl (Thế Giới Di Động)

Nguồn: thegioididong.com. robots.txt cho phép trang sản phẩm, yêu cầu crawl-delay 5 giây, cấm các đường dẫn `/commentse`, `/commentv3`, `/commentv4`.
Tiki và Shopee **không dùng** vì không cho phép thu thập tự động.

File thô (`data/raw/`):

| File | Ngành hàng | Số dòng thô | Cột |
|---|---|---|---|
| `tgdd_reviews_combined_new.csv` | Điện thoại | 4.719 | product_name, stars, content |
| `tgdd_laptop_reviews_raw.csv` | Laptop | 260 | product_name, stars, content |
| `tgdd_phukien_reviews_raw.csv` | Phụ kiện | 7.264 | product_name, stars, content, scraped_at |

Làm sạch bằng `src/clean_data.py`:

```
python src/clean_data.py --input data/raw --output data/processed
```

| Bước | Số dòng còn lại |
|---|---|
| Dữ liệu thô | 12.243 |
| Bỏ chữ giao diện bị crawl nhầm (567 dòng) | 11.676 |
| Bỏ review trùng | 10.427 |
| Bỏ review dưới 3 từ | **9.111** |

Đầu ra (`data/processed/`):
- `reviews_clean.csv`: toàn bộ review sạch, có cột `is_short`.
- `reviews_analysis.csv`: **file dùng cho mô hình** (9.111 review).
- `cleaning_log.csv`.
- Hình `reports/figures/thong_ke_du_lieu.png` cho mục "Mô tả bộ dữ liệu" (xong 8/12): `python src/data_stats.py` vẽ 4 ô (số review theo ngành hàng, điện thoại theo hãng, phân bố số sao theo ngành hàng, độ dài review) và ghi mục `DATA` vào `reports/results.md` (các bước làm sạch + bảng thống kê theo ngành hàng). Số chính: 504 sản phẩm; sao TB 3,57; 56,5% review 4–5 sao; trung vị 15 từ, 95% review ≤ 64 từ.

Các cột: `review_id, category, group, product_name, stars, content, n_words, is_short, scraped_at`.
- `category`: `dien_thoai` (3.522), `phu_kien` (5.347), `laptop` (242).
- `group`: hãng (điện thoại, laptop) hoặc loại phụ kiện.

**Các lỗi đã biết trong dữ liệu crawl:**
- Crawler lấy nhầm chữ giao diện ("Hữu ích (n) Đã dùng khoảng…", "Sẽ giới thiệu cho bạn bè, người thân"). Script đã lọc. Nếu crawl lại thì phải sửa selector.
- File điện thoại gộp 2 lần crawl, cùng máy có 2 kiểu tên ("iPhone 15 Plus" và "iPhone 15 Plus 128GB"). Script đã loại trùng.
- **Không có ngày đăng review và không có mã review gốc.** `scraped_at` là thời điểm crawl, không phải ngày đăng. Vì vậy không làm được phân tích xu hướng theo thời gian.

Ước tính bằng từ khóa, review điện thoại nhắc đến pin khoảng 31%, dịch vụ/giao hàng 22%, hiệu năng 19%, giá 14%, camera 11%. Các khía cạnh này khớp với UIT-ViSFD.

### 3.2. UIT-ViSFD (dữ liệu có nhãn để huấn luyện ABSA)

- Hugging Face: `visolex/ViSFD` (bản gốc: github.com/LuongPhan/UIT-ViSFD).
- 11.122 bình luận điện thoại (nguồn Thế Giới Di Động, 2017–2020), chia sẵn train/dev/test = 7.786 / 1.112 / 2.224 (cột `type` gốc có giá trị `train`/`dev`/`test`, đã đổi tên thành `split`).
- Tải bằng `python src/download_visfd.py` → `data/external/visfd.csv` và `data/external/label_config.json` (thứ tự 10 khía cạnh và 4 lớp `none/positive/neutral/negative` = 0/1/2/3; **không được đổi thứ tự**).
- STORAGE rất hiếm (132 câu, test chỉ 27) nên F1 dao động; trong mỗi câu, một khía cạnh chỉ có một cảm xúc.
- Nhãn có dạng `{BATTERY#Positive};{CAMERA#Negative};{OTHERS};`.
- 10 khía cạnh: SCREEN, CAMERA, FEATURES, BATTERY, PERFORMANCE, STORAGE, DESIGN, PRICE, GENERAL, SER&ACC. Thêm nhãn OTHERS.
- 3 mức cảm xúc: Positive, Neutral, Negative.
- Trích dẫn: Phan et al. (2021), "SA2SL: From Aspect-Based Sentiment Analysis to Social Listening System for Business Intelligence", KSEM 2021.
- Mô hình có sẵn để dự phòng hoặc làm baseline: `visolex/phobert-absa-smartphone`. Nếu dùng phải ghi rõ nguồn.

## 4. Mô hình và nơi chạy

| Mô hình | Chạy ở đâu | Cần GPU | Thời gian ước tính |
|---|---|---|---|
| LDA, NMF | Máy cá nhân (CPU) | Không | Vài phút |
| TF-IDF + SVM | Máy cá nhân (CPU) | Không | Dưới 1 phút |
| BERTopic | Máy cá nhân hoặc Kaggle | Không bắt buộc | CPU 10–20 phút, GPU khoảng 1 phút |
| PhoBERT fine-tune | **Kaggle (GPU T4)** | Có | GPU 20–40 phút |
| PhoBERT dự đoán | Máy cá nhân (CPU) | Không | 0,1–0,3 giây/review |

**Thiết kế ABSA (PhoBERT):** kiến trúc đa nhiệm. Đầu vào là review đã tách từ, đầu ra là 10 đầu phân loại, mỗi khía cạnh 4 lớp: không nhắc đến / tích cực / trung tính / tiêu cực.

**Độ đo:**
- Mô hình chủ đề: Topic Coherence (c_v, NPMI), Topic Diversity.
- ABSA: Accuracy, Precision, Recall, F1 (macro), theo từng khía cạnh và tổng; ma trận nhầm lẫn.

### 4.1. Các quyết định đã chốt (7/12/2026)

**Mã hóa nhãn ABSA**
- Mỗi câu là một vector 10 số theo thứ tự khía cạnh trong `label_config.json`: SCREEN, CAMERA, FEATURES, BATTERY, PERFORMANCE, STORAGE, DESIGN, PRICE, GENERAL, SER&ACC.
- Mỗi số là một lớp: **0 = không nhắc đến, 1 = tích cực, 2 = trung tính, 3 = tiêu cực**. Không đổi thứ tự khía cạnh hay lớp: đầu ra của SVM, PhoBERT và hệ thống đều được đọc theo thứ tự này.
- Chuyển chuỗi nhãn ViSFD thành vector bằng `encode_labels()` trong `src/evaluate.py`; không tự viết lại hàm đọc nhãn ở nơi khác.

**Xử lý OTHERS**
- `OTHERS` **không phải một khía cạnh hay một đầu ra của mô hình**; khi mã hóa nhãn thì bỏ qua thẻ này.
- 2.458 câu có `{OTHERS}`: 170 câu chỉ có OTHERS → vector toàn 0 (không nhắc khía cạnh nào), vẫn giữ trong train/dev/test để mô hình học trường hợp "không có khía cạnh"; 2.288 câu có OTHERS kèm khía cạnh khác → chỉ giữ các khía cạnh.
- Ở hệ thống: nếu cả 10 khía cạnh đều dự đoán 0 thì hiển thị "Không nhận ra khía cạnh cụ thể" (tương đương OTHERS).

**Đánh giá ABSA**
- Độ đo chính để so SVM với PhoBERT: **Macro-F1 4 lớp, trung bình 10 khía cạnh, trên tập test**. Báo cáo kèm F1 phát hiện khía cạnh và F1 cảm xúc (micro/macro). Định nghĩa ở đầu `src/evaluate.py`.
- Dùng đúng cách chia train/dev/test gốc của ViSFD; tham số chọn trên dev, test chỉ dùng một lần để báo cáo.
- Kết quả SVM (test): Macro-F1 4 lớp 0,620; F1 phát hiện micro 0,851; F1 cảm xúc micro 0,734. PhoBERT phải được chấm bằng cùng `evaluate()` để so sánh.
- **Kết quả PhoBERT (test, 7/12):** Macro-F1 4 lớp **0,643** (dev 0,643, checkpoint epoch 9/10); F1 phát hiện micro 0,908; F1 cảm xúc micro 0,816; đúng cả 10 khía cạnh 0,451. Hơn SVM ở mọi độ đo tổng. Điểm yếu: STORAGE (F1 phát hiện 0,069, không gán cho review crawl nào), lớp Trung tính gần như chỉ xuất hiện ở PRICE/CAMERA. **PhoBERT là mô hình ABSA dùng cho hệ thống**; không cần dùng `visolex/phobert-absa-smartphone`.

**Mô hình chủ đề**
- BERTopic là mô hình chính, **K = 10 chủ đề**, phân cụm bằng **KMeans** thay cho HDBSCAN (trên review ngắn HDBSCAN không ổn định: nhảy giữa 3 và 43 chủ đề, hoặc 30–45% review thành ngoại lai). K = 10 là K có c_v (0,624) và NPMI (0,083) cao nhất của BERTopic trong dải quét 5–30.
- Embedding: `bkai-foundation-models/vietnamese-bi-encoder` (nền PhoBERT, nhận văn bản đã tách từ). Embedding tính trên `preprocess(text)`; từ khóa chủ đề (c-TF-IDF) tính trên `preprocess_topic(text)`.
- Huấn luyện trên cả 3 ngành hàng (8.823 review còn ít nhất 2 từ sau khi bỏ stopword). Review chỉ có "ok", "tốt"… không gán chủ đề (`topic_id = -1`).
- Tên chủ đề đặt tay trong `src/topic_names.json`. Nếu huấn luyện lại ra chủ đề khác, script cảnh báo và phải đặt tên lại.
- LDA chỉ là đối chứng: lưu mô hình K = 5 (c_v cao nhất), so sánh thêm ở cùng K = 10.
- NMF (cải tiến d, 10/12) cũng chỉ là đối chứng, không lưu mô hình và không đưa vào ứng dụng. Ở K = 10, BERTopic vẫn cao nhất về c_v và NPMI (chi tiết ở mục 13.2 d và mục `TOPIC_NMF` trong `reports/results.md`).
- Dự đoán review mới: dùng `ReviewAnalyzer` trong `src/inference.py`. Hàm này embed `preprocess(t)` bằng SentenceTransformer bên trong với `normalize_embeddings=True` (giống lúc huấn luyện; `m.embedding_model.embed()` của BERTopic **không** chuẩn hóa), rồi `m.transform([preprocess_topic(t)], embeddings=emb)`. Review còn dưới 2 từ sau khi bỏ stopword → `topic_id = -1`.
- Dự đoán lại review đã huấn luyện chỉ khớp khoảng 85% với `topics_bertopic.csv`, kể cả khi dùng đúng embedding đã cache, vì UMAP `transform()` chỉ xấp xỉ vị trí mà `fit()` đã tính. Đây là đặc điểm của BERTopic/UMAP, không phải lỗi code. Với 3.522 review mẫu, dashboard dùng chủ đề trong `topics_bertopic.csv`; `inference.py` chỉ dùng cho review mới.

### 4.2. File dữ liệu và mô hình đã có

| Đường dẫn | Tạo bằng | Vai trò |
|---|---|---|
| `data/processed/reviews_analysis.csv` | `src/clean_data.py` | 9.111 review TGDĐ đã làm sạch; đầu vào mọi mô hình trên dữ liệu crawl |
| `data/processed/reviews_preprocessed.csv` | `src/preprocess.py` | Như trên, thêm `text_seg` / `text_classic` / `text_topic` |
| `data/processed/topics_bertopic.csv` | `src/topic_model.py` | Chủ đề của từng review (`topic_id`, `topic_name`); `src/db.py` lấy chủ đề cho dữ liệu mẫu từ file này |
| `reports/topics_bertopic.csv` | `src/topic_model.py` | Bảng 10 chủ đề: `topic_id, name, count, top_words`; app đọc tên và từ khóa chủ đề từ đây (không cần nạp BERTopic) |
| `data/processed/embeddings_vietnamese-bi-encoder.npz` | `src/topic_model.py` | Cache embedding, có thể xóa (sẽ tự tính lại, khoảng 4 phút) |
| `data/external/visfd.csv` | `src/download_visfd.py` | UIT-ViSFD 11.122 câu; cột `split` = train/dev/test, `label` là chuỗi nhãn gốc |
| `data/external/label_config.json` | `src/download_visfd.py` | Thứ tự 10 khía cạnh, 4 lớp, tên tiếng Việt, ánh xạ cảm xúc → lớp, thẻ bỏ qua (OTHERS). Upload kèm lên Kaggle và lưu kèm mô hình PhoBERT |
| `data/external/visfd_preprocessed.csv` | `src/absa_baseline.py` | Cache `preprocess_classic` cho ViSFD |
| `src/data_stats.py` | (code) | Thống kê mô tả dữ liệu crawl → `reports/figures/thong_ke_du_lieu.png` + mục `DATA` trong `reports/results.md` |
| `data/demo/review_shop_mau.xlsx` (+ `.csv`) | `tests/make_demo_upload.py` | 210 review của 3 điện thoại (Galaxy S24 Ultra, Realme C55, Redmi Note 14 Pro), cột "Tên sản phẩm, Hãng, Số sao, Nội dung đánh giá"; để tải lên khi demo/chụp ảnh |
| `src/evaluate.py` | (code) | Đọc nhãn (`encode_labels`, `decode_row`) và đánh giá ABSA (`evaluate`, `to_markdown`, `plot_confusion`, `write_results_section`). Dùng chung cho SVM và notebook PhoBERT; chỉ cần numpy, pandas, scikit-learn |
| `models/bertopic/` | `src/topic_model.py` | BERTopic K = 10 (safetensors, khoảng 360 KB) + `meta.json`. **Không chứa trọng số embedding**: chỉ lưu tên mô hình, lần nạp đầu trên máy mới sẽ tự tải khoảng 540 MB từ Hugging Face (cần mạng; lưu ý khi triển khai) |
| `models/lda/` | `src/topic_model.py` | LDA K = 5 + dictionary (gensim), chỉ để đối chứng |
| `models/absa_svm/svm_absa.joblib` | `src/absa_baseline.py` | TF-IDF + 10 LinearSVC; đầu vào là `preprocess_classic(text)`. Chỉ dùng trên máy local (Python 3.12) |
| `reports/results.md` | các script trong `src/` và notebook | Bảng kết quả, mỗi script chỉ ghi lại mục của mình (đánh dấu `<!-- TÊN_START/END -->`, ghi bằng `write_results_section()`). Các mục theo thứ tự trong file: `DATA` (`data_stats.py`), `TOPIC` (`topic_model.py`), `ABSA_SVM` (`absa_baseline.py`), `ABSA_PHOBERT` (chép từ kết quả Kaggle), `ABSA_LLM` (`llm_zero_shot.py --score --write`), `DEPLOY` (cải tiến b), `TOPIC_NMF` (`topic_nmf.py --write`) |
| `reports/topic_k_grid.csv`, `topic_eval.csv`, `topics_lda.csv` | `src/topic_model.py` | Số liệu quét K của BERTopic và LDA (c_v, NPMI, diversity), bảng so sánh ở K đã chọn, từ khóa LDA K = 5. `src/topic_nmf.py` đọc `topic_k_grid.csv` và `topics_bertopic.csv` để so sánh, không ghi đè |
| `kaggle_upload/` | `src/prepare_kaggle.py` | 6 file upload làm Dataset Kaggle: `visfd_seg.csv` (11.122 câu, cột `text_seg` = `preprocess(comment)`, giữ `split`), `phone_reviews_seg.csv` (3.522 review điện thoại, `text_seg`), `label_config.json` (kèm `preprocess_version`), `evaluate.py`, `preprocess.py`, `manifest.json`. Không đưa lên git |
| `notebooks/phobert_absa.ipynb` | (code) | Notebook Kaggle fine-tune PhoBERT; hướng dẫn chạy ở `notebooks/HUONG_DAN_KAGGLE.md` |
| `models/phobert-absa/` | notebook Kaggle | PhoBERT ABSA `phobert-absa-20261207-ep9` (safetensors 540 MB + tokenizer + `label_config.json` có `preprocess_version`, `max_len` 256, siêu tham số). Nạp: `AutoModelForSequenceClassification.from_pretrained(...)`, đầu vào `preprocess(text)`, `tok(..., truncation=True, max_length=256)`, `logits.view(-1, 10, 4).argmax(-1)`. CPU: nạp khoảng 14 giây, 1 review khoảng 40 ms |
| `data/processed/predictions_absa.csv` | notebook Kaggle | ABSA cho 3.522 review điện thoại: `review_id, group, product_name, stars, content`, 10 cột lớp 0–3 tên theo khía cạnh, 10 cột `conf_<khía cạnh>`, `aspects_pred`, `n_aspects`, `model_version`. `src/db.py` nạp file này vào `data/app.db`; Dashboard đọc từ DB |
| `data/app.db` | `src/db.py` | SQLite của hệ thống. **Đã nạp dữ liệu mẫu** (8/12): 82 sản phẩm, 3.522 review (`source = tgdd_mau`), 5.887 dòng predictions; hiện không có bộ dữ liệu tải lên nào. Tạo lại: `python src/db.py --reset` |
| `tests/` | (code) | Script kiểm thử: phần lõi viết 8/12 (đọc file tải lên, DB, inference, các trang bằng Streamlit AppTest, xuất biểu đồ để xem); thêm một script cho mỗi cải tiến (a)–(d). Cách chạy và nội dung từng script: `tests/README.md` |
| `src/inference.py` | (code) | `ReviewAnalyzer(mock=None, use_topic=True)`: `analyze(text)` → dict (`aspects` [{aspect, aspect_vi, sentiment, sentiment_vi, label, confidence}], `no_aspect`, `labels`, `topic_id`, `topic_name`, `truncated`, `is_empty`…); `analyze_batch(texts, progress=fn(done, total))` → DataFrame có cùng các cột như `predictions_absa.csv`, thêm `aspects_vi, topic_id, topic_name, n_tokens, truncated, is_empty`; `topic_keywords()`. MOCK bằng `mock=True` hoặc `ABSA_MOCK=1`. Báo lỗi nếu `preprocess_version` của mô hình lệch `src/preprocess.py`. Đã kiểm tra: khía cạnh khớp 100% với `predictions_absa.csv`. CPU: nạp 4 giây (lần gọi chủ đề đầu tiên nạp thêm BERTopic); 1 review khoảng 150 ms (74 ms nếu `use_topic=False`); 1.000 review 97 giây (39 giây nếu không tính chủ đề) |
| `src/llm_zero_shot.py` | (code) | Cải tiến (a): so sánh Gemini zero-shot với PhoBERT/SVM trên 200 câu test ViSFD (mục 13.2) |
| `src/remote_assets.py` | (code) | Cải tiến (b): khi `REMOTE_ASSETS=1`, tải mô hình + `label_config.json` + `app.db` mẫu từ repo HF riêng tư `HF_ASSET_REPO` về đúng đường dẫn như máy local; không đặt biến thì không làm gì |
| `deploy/upload_assets.py`, `deploy/HUONG_DAN_DEPLOY.md` | (code) | Đưa mô hình + CSDL mẫu (tạo mới, chỉ `tgdd_mau`) lên `Rustle04/do-an-demo-assets` (riêng tư); hướng dẫn deploy trên Streamlit Cloud |
| `app/requirements.txt` | (code) | Thư viện cho máy chủ Linux (Streamlit Cloud đọc file này trước file ở gốc); torch CPU qua `--find-links` |
| `src/topic_nmf.py` | (code) | Cải tiến (d): NMF (scikit-learn) trên TF-IDF của `text_topic`, chấm cùng cách với `topic_model.py` (import hàm của file đó, không huấn luyện lại BERTopic/LDA). Không có `--write` thì chỉ in kết quả. `--write` ghi `reports/topic_nmf_k_grid.csv` (8 K Frobenius + 1 dòng KL ở K = 10; cột `model, K, c_v, npmi, diversity, loss, fit_seconds, largest_share, unassigned`), `reports/topics_nmf.csv` (`topic, count, top_words` ở K = 10), `reports/figures/topic_coherence_k_3models.png`, mục `TOPIC_NMF` trong `results.md`. Chạy khoảng 1,5 phút (phần lâu nhất là tính c_v bằng gensim). Phần nhận xét định tính trong `results.md` là hằng số `INTERPRETATION` viết tay trong script; đổi cấu hình NMF thì phải đọc lại từ khóa và sửa hằng số này |
| `reports/llm/` | `src/llm_zero_shot.py` | `sample_ids.csv` (200 câu đã chọn), `llm_predictions.csv` (dự đoán từng câu của 3 mô hình + token/thời gian LLM), `llm_per_aspect.csv` |
| `data/processed/llm_cache/` | `src/llm_zero_shot.py` | Phản hồi thô của Gemini, mỗi câu một file JSON (không có trên git) |
| `reports/phobert/` | notebook Kaggle | Kết quả chi tiết PhoBERT: F1 theo khía cạnh dev/test, `train_log.csv`, `test_predictions.csv`, `versions.json`, ma trận nhầm lẫn (bản chép ở `reports/figures/phobert_confusion_test.png`) |

## 5. Quy trình Kaggle → máy cá nhân

0. **Trạng thái (8/12/2026): đã chạy xong trên Kaggle (Tesla T4, 8 phút 45 giây) và đã đưa kết quả vào dự án** (`models/phobert-absa/`, `data/processed/predictions_absa.csv`, `reports/phobert/`, mục `ABSA_PHOBERT` trong `reports/results.md`). Kaggle dùng Python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2; máy local nạp bằng transformers 5.26.0, dự đoán khớp 100% với Kaggle, nên giữ phiên bản local trong `requirements.txt` (phiên bản Kaggle ghi ở chú thích đầu file).
1. Kaggle: chạy `python src/prepare_kaggle.py` rồi upload 6 file trong `kaggle_upload/` làm Dataset (văn bản **đã tách từ sẵn trên máy** bằng `preprocess()`, nên notebook không cần underthesea). Import `notebooks/phobert_absa.ipynb`, bật GPU T4 + Internet, Save & Run All. Các bước chi tiết: `notebooks/HUONG_DAN_KAGGLE.md`.
   - Thiết kế notebook: `AutoModelForSequenceClassification` (`vinai/phobert-base`) với 40 logit = 10 khía cạnh × 4 lớp, logit `j*4 + c` là khía cạnh `j` lớp `c`; loss = trung bình CE của 10 khía cạnh. Máy local nạp bằng `AutoModelForSequenceClassification.from_pretrained("models/phobert-absa")` rồi `logits.view(-1, 10, 4).argmax(-1)`, không cần lớp tự viết. Cắt ở 256 token (giữ đầu câu).
   - Siêu tham số: lr 3e-5, batch 32, tối đa 10 epoch, dừng sớm sau 3 epoch không tăng Macro-F1 dev, warmup 10%, weight decay 0,01, fp16, seed 42, `class_weight=None` (có tùy chọn `"sqrt"`).
   - Đầu ra `/kaggle/working/phobert_absa_output.zip`: `phobert-absa/` → `models/phobert-absa/`; `predictions_absa.csv` → `data/processed/`; `results/` → `reports/phobert/` (có `phobert_results.md` để chép vào `reports/results.md`, `phobert_confusion_test.png` chép sang `reports/figures/`, `versions.json` để chỉnh `requirements.txt`).
   - `predictions_absa.csv`: `review_id, group, product_name, stars, content`, 10 cột lớp (0–3) đặt tên theo khía cạnh, 10 cột `conf_<khía cạnh>`, `aspects_pred`, `n_aspects`, `model_version`. Đánh giá bằng `evaluate()` / `to_markdown()` trong `src/evaluate.py` (cùng hàm đã chấm SVM) để hai mô hình so sánh được; độ đo chính là Macro-F1 4 lớp trên tập test.
2. Lưu: `model.save_pretrained("phobert-absa")` và `tokenizer.save_pretrained("phobert-absa")`, lưu kèm file cấu hình nhãn (danh sách khía cạnh, thứ tự lớp). Nén lại, tải từ Output hoặc đẩy lên Hugging Face Hub ở chế độ private.
3. Kaggle: chạy dự đoán cho toàn bộ review điện thoại, lưu ra `data/processed/predictions_absa.csv` để dashboard đọc.
4. Máy cá nhân: giải nén vào `models/phobert-absa/`, nạp bằng `from_pretrained("models/phobert-absa")`.

**Quy tắc bắt buộc:**
- **Tiền xử lý dùng chung một file `src/preprocess.py`** cho Kaggle và máy cá nhân (chuẩn hóa, tách từ bằng `underthesea`). Lệch tiền xử lý thì mô hình vẫn chạy nhưng kết quả sai mà không báo lỗi.
  - Hàm: `preprocess()` cho PhoBERT (giữ dấu câu), `preprocess_classic()` cho TF-IDF + SVM (bỏ dấu câu), `preprocess_topic()` cho LDA/từ khóa chủ đề (bỏ thêm stopword, số). Stopword chỉ dùng cho mô hình chủ đề, không dùng cho ABSA. Nếu đã có kết quả `preprocess()` thì dùng `classic_from_seg(seg)` / `topic_from_seg(seg)` để khỏi tách từ lại (kết quả giống hệt, đã kiểm tra trên 9.111 review).
  - Nếu chạy `preprocess.py` trên Kaggle thì cài đúng `underthesea==9.5.0` (file dùng hàm nội bộ `token_normalize` của bản này). Notebook PhoBERT hiện không cần, vì dữ liệu đã tách từ sẵn bằng `src/prepare_kaggle.py`. Ghi `PREPROCESS_VERSION` vào file cấu hình nhãn khi lưu mô hình (notebook đã làm).
  - `python src/preprocess.py` tạo `data/processed/reviews_preprocessed.csv` (thêm cột `text_seg`, `text_classic`, `text_topic`). Đọc lại thì nhớ `fillna("")`: 14 review chỉ có "ok" bị rỗng ở `text_topic`.
- **Cố định phiên bản thư viện:** chạy `pip show transformers torch` trên Kaggle, ghi đúng phiên bản đó vào `requirements.txt`. Kaggle có thể chạy Python khác 3.12; điều này không sao, vì PhoBERT lưu bằng `save_pretrained` (safetensors) không phụ thuộc phiên bản Python. Thứ phải khớp là phiên bản thư viện.
- Mô hình lưu bằng `joblib`/pickle (SVM, LDA, vectorizer) phải huấn luyện và dùng trên cùng môi trường (máy local, Python 3.12). Không huấn luyện chúng trên Kaggle rồi mang về.
- Không đẩy `data/` và `models/` lên Git.
- Dùng `underthesea`, không dùng VnCoreNLP (cần Java, dễ lỗi trên Windows).

### 5.1. Môi trường local

- **Python 3.12**, môi trường ảo `.venv` ở thư mục gốc. Không dùng Python 3.13.
- Hệ điều hành: Windows, terminal trong VSCode. Kích hoạt bằng `.venv\Scripts\activate`.
- Thứ tự cài (cài và kiểm tra `underthesea` trước tiên, vì đây là thư viện dễ lỗi nhất):

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install underthesea
python -c "from underthesea import word_tokenize; print(word_tokenize('màn hình đẹp pin trâu', format='text'))"
#  → phải in ra: màn_hình đẹp pin trâu
pip install pandas scikit-learn gensim openpyxl
pip install torch --index-url https://download.pytorch.org/whl/cpu   # bản CPU, nhẹ hơn
pip install transformers datasets bertopic sentence-transformers
pip install streamlit plotly python-dotenv
pip freeze > requirements.txt
```

- Máy local chỉ cần **PyTorch bản CPU**: không huấn luyện PhoBERT trên máy, chỉ dự đoán.
- Nếu `underthesea` không cài được trên 3.12: cài thêm Python 3.11, xóa `.venv`, tạo lại bằng `py -3.11 -m venv .venv`, rồi cập nhật dòng "Python 3.12" ở mục này.
- **Thông tin bí mật** (token Hugging Face, khóa Gemini) để trong file `.env` ở thư mục gốc, đọc bằng `python-dotenv`: `HF_TOKEN=...`, `GEMINI_API_KEY=...` (mỗi biến một dòng, không có dấu cách quanh `=`). Trên Kaggle dùng mục Add-ons → Secrets. Không bao giờ ghi token vào code hay notebook. `.env` phải có trong `.gitignore`.
- Kiểm tra môi trường đạt khi: `python src/clean_data.py --input data/raw --output data/processed` in ra **9.111** ở dòng cuối, và lệnh tách từ ở trên chạy đúng.
- **Đã cài (7/12/2026):** Python 3.12.10, underthesea 9.5.0, pandas 3.1.2, scikit-learn 1.9.1, gensim 4.4.0, torch 2.15.0+cpu, transformers 5.26.0, bertopic 0.17.4, sentence-transformers 6.3.0, streamlit 1.68.0. `pip check` không báo xung đột.
- Terminal PowerShell có thể lỗi khi in tiếng Việt: đặt `$env:PYTHONIOENCODING="utf-8"` trước khi chạy script.
- `requirements.txt` ghi phiên bản local (`torch==2.15.0+cpu`, `transformers==5.26.0`). Hai dòng chú thích đầu file ghi phiên bản Kaggle đã huấn luyện PhoBERT (Python 3.13.16, torch 2.11.0+cu130, transformers 5.20.2). **Đã chốt 8/12: không hạ transformers local**, vì đã kiểm tra mô hình nạp bằng 5.26.0 cho dự đoán khớp 100% với Kaggle.
- Phiên 8/12 không cài thêm thư viện nào (plotly 7.2.0, openpyxl 3.1.5 đã có sẵn). Phiên 8/12 (cải tiến a) cài thêm `google-genai` 3.8.0. Phiên 9–10/12 (cải tiến b, c, d) không cài thêm thư viện nào. Phiên 19/12 cài `python-docx` 1.2.0 (kéo theo `lxml` 6.2.1) để tạo báo cáo Word; chỉ ghi vào `requirements.txt` gốc, **không** thêm vào `app/requirements.txt` vì ứng dụng không dùng; `pip check` sạch. Máy có Microsoft Word (dùng qua COM để cập nhật mục lục), không có pandoc, graphviz, LibreOffice. Máy có Chrome (dùng chế độ headless để chụp biểu đồ), **không có Node.js**, không có `kaleido`. Vì không có Node.js, kiểm tra bảng màu bằng bản Python `validate_palette.py` (script kiểm tra bảng màu, chạy bằng Python).

Các cách lưu mô hình khác:
- BERTopic: `topic_model.save(path, serialization="safetensors", save_ctfidf=True, save_embedding_model="<tên mô hình embedding>")`
- LDA (gensim): `lda.save()` cộng `dictionary.save()`
- SVM / Logistic Regression: `joblib.dump()` cho cả mô hình lẫn TF-IDF vectorizer

## 6. Hệ thống

**Hệ thống giải quyết việc gì:** người bán đưa review sản phẩm vào, hệ thống cho biết khách đang khen, chê khía cạnh nào và đang nói về những chủ đề gì.
Chức năng tải file lên thay cho việc kết nối API của sàn: người bán xuất review từ trang quản lý shop ra CSV rồi đưa vào hệ thống.

### 6.0. Trạng thái hiện tại (cập nhật 10/12/2026)

**Chạy ứng dụng** (từ thư mục gốc):
```powershell
.venv\Scripts\activate
$env:PYTHONIOENCODING="utf-8"
streamlit run app/Home.py
```
- **Đang dùng mô hình thật:** PhoBERT (`models/phobert-absa`, `phobert-absa-20261207-ep9`) và BERTopic (`models/bertopic`, K = 10). MOCK chỉ bật khi đặt `$env:ABSA_MOCK="1"` (hiện không đặt). Thanh bên của mọi trang hiện phiên bản mô hình, kèm cảnh báo nếu đang ở MOCK.
- **Lần đầu mở trang Phân tích nhanh hoặc bấm Phân tích ở trang Tải dữ liệu:** nạp PhoBERT + BERTopic khoảng 10 giây (có spinner), sau đó được giữ trong `st.cache_resource`. Trang chủ, Dashboard và So sánh không nạp mô hình.
- **CSDL `data/app.db` đã có dữ liệu mẫu** (3.522 review điện thoại, 82 sản phẩm, 5.887 lượt nhắc khía cạnh). Nếu xóa file này, lần mở app tiếp theo sẽ tự tạo lại và nạp mẫu (khoảng 0,5 giây).
- **Bản demo trực tuyến:** https://review-absa-data.streamlit.app/ (riêng tư; người dùng kiểm tra 9/12, và xem lại Trang chủ mới ngày 10/12: ổn). Cùng code với máy local; chỉ khác là khi có `REMOTE_ASSETS=1` (đặt trong Secrets của Streamlit Cloud), `app/common.py` tải mô hình và CSDL mẫu từ Hugging Face trước khi chạy trang, và thanh bên có dòng "Bản demo trực tuyến…". Máy local không đặt biến này nên không đổi gì.

| Trang | File | Trạng thái |
|---|---|---|
| Trang chủ | `app/Home.py` | Xong, nâng cấp 9/12 (cải tiến c): vấn đề/giải pháp, ví dụ kết quả tĩnh, cách dùng 3 bước, 4 thẻ chức năng có liên kết, 3 chỉ số từ DB, mục Về mô hình; không nạp mô hình |
| Phân tích nhanh | `app/pages/1_Phan_tich_nhanh.py` | Xong |
| Tải dữ liệu | `app/pages/2_Tai_du_lieu.py` (+ `app/upload_utils.py`) | Xong |
| Dashboard | `app/pages/3_Dashboard.py` | Xong (gồm cả "Vấn đề cần chú ý", chức năng "Nên có" ở 6.1) |
| So sánh | `app/pages/4_So_sanh.py` | Xong (8/12) |
| Đăng nhập | — | Không làm (chức năng "Nên có"; DB chưa có cột chủ sở hữu) |

Phần dùng chung: `app/common.py` (`get_analyzer()`, `get_db()`, màu cảm xúc và 2 màu so sánh `series_a`/`series_b` trong `CHART_COLORS`, `style_figure()` cho plotly, `topic_table()`, `fmt_int`/`fmt_pct` theo kiểu số Việt Nam 1.234 và 56%, review tiêu biểu `representative(rev, pred, aspect, label, k)` / `show_review()` / `md_escape()` / `stars_text()` dùng chung cho Dashboard và So sánh). Mỗi trang đặt `sys.path.insert(0, <thư mục app>)` rồi `from common import ...`; `common` tự thêm `src/` vào đường dẫn.

**Thời gian đã đo (CPU, máy local):**

| Việc | Thời gian |
|---|---|
| Nạp PhoBERT | khoảng 4 giây (warmup gồm cả BERTopic: khoảng 11 giây) |
| 1 review (`inference.py --benchmark`) | khoảng 150 ms có chủ đề; khoảng 74 ms không chủ đề |
| 1.000 review | 94–97 giây có chủ đề; 39 giây không chủ đề (đo lại 8/12; bảng đầy đủ ở `reports/test_cases.md` mục 3) |
| Trên trang Phân tích nhanh | khoảng 120 ms review thường, khoảng 30 ms "ok"/emoji, khoảng 560 ms review 522 token |
| Trang Tải dữ liệu, 31 review | 5 giây |
| PhoBERT trên GPU T4 (Kaggle) | 3.522 review trong 1,8 giây |

### 6.1. Chức năng

| Mức | Chức năng | Mô tả |
|---|---|---|
| Bắt buộc | Phân tích một review | Nhập một câu, trả về khía cạnh được nhắc tới, cảm xúc từng khía cạnh, chủ đề |
| Bắt buộc | Phân tích hàng loạt | Tải lên CSV/Excel, chọn cột nội dung, chạy mô hình cho tất cả, tải kết quả về |
| Bắt buộc | Dashboard tổng quan | Tỷ lệ khen/chê theo khía cạnh, phân bố số sao, chủ đề chính kèm từ khóa |
| Bắt buộc | Xem theo sản phẩm, theo hãng | Lọc theo máy hoặc hãng; so sánh 2 sản phẩm |
| Nên có | Vấn đề cần chú ý | Khía cạnh bị chê nhiều nhất, kèm vài review tiêu biểu |
| Nên có | Đăng nhập đơn giản | Mỗi người bán có dữ liệu riêng |
| Không làm | Crawl theo lịch, API sàn, cảnh báo xu hướng | Ghi vào hướng phát triển |

### 6.2. Kiến trúc và công nghệ

```
Streamlit (giao diện, nhiều trang)
   │
   ├── src/preprocess.py   → chuẩn hóa, tách từ (dùng chung với Kaggle)
   ├── src/inference.py    → PhoBERT (ABSA) + BERTopic (chủ đề)
   └── src/db.py           → SQLite: lưu sản phẩm, review, kết quả
```

- Streamlit cho giao diện, SQLite cho dữ liệu (một file, không cần server).
- FastAPI tách riêng: chỉ làm nếu dư thời gian.
- Triển khai: bản demo trên Streamlit Community Cloud (https://review-absa-data.streamlit.app/, miễn phí, link giới hạn người xem); mô hình tải từ repo riêng tư trên Hugging Face khi `REMOTE_ASSETS=1`. Chi tiết ở mục 13.2 (b) và `deploy/HUONG_DAN_DEPLOY.md`. (HF Spaces chạy Streamlit nay cần gói trả phí.)
- Mô hình nạp một lần bằng `st.cache_resource`, không nạp lại mỗi lần bấm nút.
- Chế độ mô hình giả: `ReviewAnalyzer(mock=True)` hoặc `ABSA_MOCK=1` trả kết quả ngẫu nhiên (cố định theo nội dung) đúng định dạng. Hiện app đã chạy bằng PhoBERT thật; MOCK chỉ để thử giao diện trên máy chưa có mô hình.

### 6.3. Các trang

1. **Trang chủ:** hệ thống làm gì, cho ai, dùng thế nào. Nâng cấp 9/12 (cải tiến c), mô tả bên dưới.
2. **Phân tích nhanh:** ô nhập review và nút "Phân tích". Kết quả là các thẻ khía cạnh có màu: xanh là khen, đỏ là chê, xám là trung tính.
   - **Màu đã chốt (8/12), dùng chung mọi trang (`app/common.py`):** khen = **xanh dương** (`#257de0`, nền tối `#338ced`), chê = đỏ (`#ec4647` / `#eb6263`), trung tính = xám (`#a3a3a3` / `#555555`). Không dùng xanh lá ↔ đỏ vì người mù màu đỏ-lục khó phân biệt. Đã kiểm tra độ phân biệt (OKLab, mô phỏng mù màu) ở cả nền sáng lẫn tối. Màu luôn đi kèm chữ "Khen/Chê/Trung tính"; mọi biểu đồ có tooltip và bảng số liệu.
3. **Tải dữ liệu:** tải file lên, chọn cột nội dung (và cột sản phẩm, số sao nếu có), chạy phân tích có thanh tiến độ, xem trước, tải kết quả về.
4. **Dashboard:** bộ lọc hãng, sản phẩm, số sao. Gồm biểu đồ khen/chê theo khía cạnh, chủ đề BERTopic, review tiêu biểu.
5. **So sánh:** chọn 2 sản phẩm, xem khía cạnh nào máy này hơn máy kia. Đã làm (8/12), mô tả bên dưới.

Đã làm (8/12, riêng Trang chủ nâng cấp 9/12):
- **Trang chủ** (`app/Home.py`), **không nạp mô hình** (không gọi `get_analyzer()`), mở khoảng 0,6 giây. Từ trên xuống:
  - Tiêu đề `APP_NAME`, một câu giới thiệu, 2 liên kết `st.page_link`: "Thử phân tích một review" (Phân tích nhanh), "Xem Dashboard dữ liệu mẫu".
  - Hai thẻ cạnh nhau: "Vấn đề" (người bán không đọc xuể review; số sao không nói khách chê điều gì; lời chê lặp lại bị bỏ sót) và "Hệ thống làm gì" (10 khía cạnh khen/chê; chủ đề kèm từ khóa; tổng hợp theo hãng, sản phẩm, vấn đề cần chú ý, so sánh).
  - "Ví dụ kết quả" **tĩnh**: một câu review, các thẻ khía cạnh vẽ bằng `aspect_cards_html()` của `common.py`, chủ đề. Đây là kết quả thật của PhoBERT + BERTopic, chạy một lần ngày 9/12 rồi ghi cứng (hằng số `EXAMPLE_TEXT`, `EXAMPLE_ASPECTS`, `EXAMPLE_TOPIC`); có dòng chú thích nói rõ là kết quả lưu sẵn.
  - "Cách dùng" 3 bước: xuất review từ trang quản lý shop → tải lên và phân tích (liên kết trang Tải dữ liệu) → xem kết quả (liên kết Dashboard).
  - "Các chức năng": 4 thẻ trong `st.grid`, mỗi thẻ một `st.page_link` tới trang tương ứng và một dòng mô tả.
  - "Dữ liệu trong hệ thống": 3 `st.metric` từ `db.stats(get_db())`, giữ nguyên nhãn cũ (Review trong hệ thống, Sản phẩm, Lượt nhắc khía cạnh), định dạng bằng `fmt_int`; chú thích nguồn dữ liệu (thegioididong.com, theo robots.txt, không lưu thông tin người đánh giá).
  - Mục mở rộng "Về mô hình": phiên bản `model_version_light()`; Macro-F1 4 lớp 0,643 (SVM 0,620), F1 phát hiện 0,908, F1 cảm xúc 0,816 (hằng số `PHOBERT_*`, `SVM_MACRO_F1`, ghi cứng theo `reports/results.md`); BERTopic 10 chủ đề trên 8.823 review; 10 khía cạnh; hạn chế đã biết (hiếm khi nhận ra Bộ nhớ, đọc nhầm "giá hơi cao" thành khen, độ tin cậy dưới 60% ghi "chưa chắc").
- **Phân tích nhanh** (`app/pages/1_Phan_tich_nhanh.py`): có 4 nút ví dụ (khen và chê, dịch vụ, lỗi máy, teencode), ô nhập tối đa 5.000 ký tự. Kết quả gồm:
  - Thẻ khía cạnh có màu, kèm chữ Khen/Chê/Trung tính và độ tin cậy; dưới 60% thì ghi "chưa chắc".
  - Chủ đề kèm từ khóa.
  - Thông báo riêng cho: ô trống, review chỉ có emoji, không nhận ra khía cạnh, review dài bị cắt ở 256 token.
  - Mục mở rộng "Chi tiết kỹ thuật": văn bản sau tiền xử lý, nhãn của cả 10 khía cạnh, thời gian chạy.
  - Kết quả giữ trong `st.session_state`.
- **Tải dữ liệu** (`app/pages/2_Tai_du_lieu.py`, đọc file trong `app/upload_utils.py`):
  - Nhận `.csv` (tự nhận UTF-8/UTF-8 BOM/UTF-16/cp1258, dấu phân cách `,` `;` tab `|`) và `.xlsx`. Dòng đầu phải là tên cột.
  - Tự đoán cột nội dung/sản phẩm/hãng/số sao. Bỏ dòng trống. Tối đa 5.000 dòng mỗi lần. Có công tắc "Phân tích chủ đề" (tắt thì nhanh hơn khoảng 2,5 lần).
  - Có thanh tiến độ. Tải kết quả về dạng CSV/Excel (giữ cột gốc, thêm cột tóm tắt, 10 cột khía cạnh ghi Khen/Chê/Trung tính, cột chủ đề). Lưu vào DB với `source` = tên bộ dữ liệu (có ghi đè và xóa). File mẫu tải về được.
- **Dashboard** (`app/pages/3_Dashboard.py`):
  - Đọc từ SQLite. Bộ lọc một hàng: bộ dữ liệu (mẫu đứng đầu), hãng, sản phẩm, số sao.
  - 4 chỉ số: số review, sao trung bình, % review có lời chê, khía cạnh bị chê nhiều nhất.
  - Biểu đồ thanh phân kỳ khen/chê theo khía cạnh (chê trái, khen phải, trung tính chia đôi ở giữa; xem theo số lượt hoặc tỷ lệ).
  - Phân bố số sao; chủ đề chính (tooltip có từ khóa và % có lời chê).
  - "Vấn đề cần chú ý": 3 khía cạnh bị chê nhiều nhất kèm review tiêu biểu (độ tin cậy cao, dài 6–60 từ). "Xem review theo khía cạnh". Biểu đồ dùng plotly.
  - Dashboard **không nạp PhoBERT** (đọc phiên bản mô hình và tên chủ đề từ file).
- **So sánh** (`app/pages/4_So_sanh.py`), không nạp mô hình, đọc từ SQLite:
  - Chọn bộ dữ liệu (dùng chung lựa chọn với Dashboard), rồi mỗi bên chọn hãng → sản phẩm (sắp theo số review). Mặc định là 2 máy nhiều review nhất (iPhone 13 128GB và Xiaomi Redmi Note 13). Chọn trùng máy thì cảnh báo; bộ dữ liệu dưới 2 sản phẩm thì báo không so sánh được.
  - Hai thẻ tổng quan: số review, sao trung bình, % review có lời chê.
  - Độ đo: **tỷ lệ khen = lượt khen / lượt nhắc** (khen + trung tính + chê) của từng máy. Chỉ so sánh khía cạnh mà **mỗi máy có ít nhất 5 lượt nhắc** (`MIN_MENTIONS`); còn lại ghi "ít dữ liệu". Chênh **từ 10 điểm phần trăm** (`MARGIN`) mới nói máy này "hơn", dưới mức đó là "tương đương".
  - Câu tóm tắt "A được khen nhiều hơn ở … (+n điểm); B … ; Tương đương: …"; biểu đồ dumbbell (mỗi khía cạnh 2 chấm nối nhau, sắp theo chênh lệch, nhãn số ghi kèm chữ A/B, tooltip có số lượt khen/trung tính/chê, có `alt=`); bảng số liệu; review tiêu biểu mỗi bên theo khía cạnh + cảm xúc (mặc định khía cạnh chênh nhiều nhất, cảm xúc Chê).
  - Màu: máy A **tím** (`#6a4ce2`, nền tối `#9887ef`), máy B **cam** (`#f47230` / `#e76624`); không dùng xanh dương/đỏ để khỏi lẫn với khen/chê. Đã chạy `validate_palette.py` (script kiểm tra bảng màu): đạt mọi kiểm tra ở cả hai nền (ΔE mù màu 32,0 sáng / 27,2 tối); cam trên nền sáng chỉ 2,88:1 nên luôn có nhãn số và bảng số liệu. Đã xuất ảnh biểu đồ (nền sáng/tối) để xem: nhãn không chồng nhau.

Dữ liệu 3.522 review điện thoại đã crawl được nạp sẵn làm dữ liệu mẫu, để khi demo mở lên là có nội dung ngay.

### 6.4. Cơ sở dữ liệu (SQLite, `data/app.db`)

| Bảng | Các cột chính |
|---|---|
| `products` | id, name, brand, category |
| `reviews` | id, product_id, content, stars, source, source_id, **topic_id**, topic_model, created_at |
| `predictions` | review_id, aspect, sentiment, label (1–3), confidence, model_version; khóa chính (review_id, aspect) |

- **Đã chốt 8/12:** `topic_id` đặt ở `reviews`, không ở `predictions`, vì mỗi review có đúng một chủ đề (-1 = không xác định) nhưng có thể có nhiều khía cạnh. `predictions` chỉ lưu khía cạnh được nhắc (lớp 1–3); review không có khía cạnh thì không có dòng nào.
- `source` = `tgdd_mau` cho dữ liệu mẫu, tên file cho dữ liệu tải lên. `delete_source()` xóa theo nguồn (xóa luôn dự đoán và sản phẩm không còn review).
- Dữ liệu mẫu (`python src/db.py`, hoặc tự động lần đầu mở app): 3.522 review, 82 sản phẩm, 5.887 dòng predictions. Khía cạnh lấy từ `predictions_absa.csv`, chủ đề từ `topics_bertopic.csv`. Tên sản phẩm giữ nguyên như khi crawl (một số máy có 2 kiểu tên, ví dụ "iPhone 14" và "iPhone 14 128GB"; không tự gộp).
- Hàm truy vấn cho Dashboard/So sánh: `get_reviews()`, `get_predictions()` (dạng dài), `aspect_summary()`, `get_products()`, `stats()`; lọc bằng `brands`, `product_ids`, `stars`, `sources`. Lưu kết quả tải lên: `save_reviews(conn, reviews_df, analyze_batch_df, source)`.

### 6.5. Kiểm thử

- Ca thử chức năng: review rỗng, review chỉ có emoji, review rất dài (trên 256 token), file sai định dạng, file thiếu cột, file trống.
- Đo thời gian: một review, và 1.000 review trên CPU.
- Kết quả ghi ở `reports/test_cases.md` (dùng cho Chương 3): 62 ca kiểm thử theo 8 nhóm (PT, TL, HL, DB, SS, CS, MH, TC – Trang chủ thêm 9/12), bảng thời gian xử lý, hạn chế phát hiện qua kiểm thử. Bảng thời gian xử lý trong file đó là số đo ngày 8/12. Chạy lại toàn bộ kiểm thử ngày 9/12 (sau c) và 10/12 (sau d), đều đạt. Cải tiến (d) không đổi ứng dụng nên không thêm ca vào `test_cases.md`.
- **Đã chạy (8/12), kết quả đều đạt:** tất cả các ca thử trên, cộng thêm các ca dưới đây. Số đo thời gian ở mục 6.0. Script để chạy lại nằm trong `tests/`. Đã ghi vào `reports/test_cases.md`.
  - Ô chỉ có khoảng trắng; review "ok"; review không có khía cạnh.
  - File CSV ở bảng mã cp1258 / UTF-16, phân cách bằng `;` hoặc tab.
  - File chỉ có dòng tiêu đề; file nhị phân bị đổi đuôi `.csv`; file Excel giả; file `.pdf` (Streamlit tự chặn đuôi không cho phép).
  - Dòng trống trong file; số sao sai ("9", "abc"); thiếu cột hãng; ghi đè và xóa bộ dữ liệu.
  - Các bộ lọc Dashboard; chế độ MOCK.
- **Ảnh chụp app:** đã có 5 ảnh `reports/figures/app_*.png` (chụp 8/12, có trên git); `app_trang_chu.png` là Trang chủ **cũ** (trước cải tiến c), phải chụp lại khi làm báo cáo. Chrome headless không chụp được trang Streamlit (trang dựng bằng websocket nên ảnh ra trắng). Biểu đồ Dashboard thì chụp được bằng cách xuất HTML qua `tests/render_charts.py`. Ảnh từng trang cho Chương 3 phải chụp tay trong trình duyệt (hoặc cài Playwright nếu cần tự động).
- **Kiểm tra app thật không cần trình duyệt (dùng từ 9/12):** chạy `streamlit run app/Home.py --server.headless=true --server.address=127.0.0.1 --server.port=8765 --server.enableAgentApi=true` ở nền, rồi gửi POST tới `http://127.0.0.1:8765/_stcore/agent/interact` (body `{}` để mở trang chủ, `{"page": "Dashboard"}` để mở trang khác, `{"session_id": …, "trigger": {"key": …}}` để bấm nút). Kết quả trả về cây phần tử dạng JSON, có `status` (`ready`/`error`) và phần tử `exception` nếu lỗi. Cách này kiểm tra trang chạy và log không có cảnh báo, nhưng không cho biết giao diện trông thế nào (vẫn phải nhờ người dùng xem). Chỉ bật cờ `enableAgentApi` trên dòng lệnh, không ghi vào `.streamlit/config.toml`.

### 6.6. Phần hệ thống trong báo cáo (Chương 3)

Sơ đồ use case, sơ đồ kiến trúc, sơ đồ luồng xử lý, ERD 3 bảng, ảnh chụp từng trang kèm mô tả, bảng ca kiểm thử và thời gian xử lý.
ERD phải vẽ theo schema thật ở mục 6.4: `topic_id` nằm ở bảng `reviews`, không ở `predictions`.

## 7. Cấu trúc thư mục

```
do-an/
├── README.md                # tài liệu dự án (file này)
├── data/                    # KHÔNG đưa lên git
│   ├── raw/                 # 3 file CSV crawl
│   ├── processed/           # reviews_analysis.csv, predictions_absa.csv...
│   ├── external/            # visfd.csv, label_config.json (UIT-ViSFD)
│   ├── demo/                # review_shop_mau.xlsx/.csv: file mẫu để tải lên khi demo
│   └── app.db               # SQLite của hệ thống
├── models/                  # KHÔNG đưa lên git (tải về từ Kaggle)
│   ├── phobert-absa/
│   ├── bertopic/
│   ├── lda/
│   └── absa_svm/            # svm_absa.joblib (chỉ dùng trên máy local)
├── kaggle_upload/           # KHÔNG đưa lên git; tạo bằng src/prepare_kaggle.py, upload làm Dataset Kaggle
├── deploy/                  # bản demo trực tuyến: upload_assets.py (mô hình + CSDL mẫu lên HF riêng tư), HUONG_DAN_DEPLOY.md
├── notebooks/               # phobert_absa.ipynb (Kaggle), HUONG_DAN_KAGGLE.md
├── tests/                   # script kiểm thử (xem tests/README.md); test_home_page.py (c), test_topic_nmf.py (d)…
├── src/
│   ├── clean_data.py        # đã có
│   ├── data_stats.py        # thống kê mô tả dữ liệu, hình thong_ke_du_lieu.png
│   ├── preprocess.py        # DÙNG CHUNG cho huấn luyện và chạy local
│   ├── topic_model.py       # LDA, BERTopic
│   ├── topic_names.json     # tên chủ đề BERTopic (đặt tay)
│   ├── download_visfd.py    # tải UIT-ViSFD, tạo label_config.json
│   ├── evaluate.py          # đọc nhãn + độ đo ABSA, DÙNG CHUNG cho SVM và notebook PhoBERT
│   ├── absa_baseline.py     # TF-IDF + SVM
│   ├── prepare_kaggle.py    # tách từ ViSFD + review điện thoại, gom file vào kaggle_upload/
│   ├── inference.py         # nạp mô hình, dự đoán (có chế độ MOCK)
│   ├── db.py                # tạo bảng, nạp dữ liệu mẫu, truy vấn
│   ├── llm_zero_shot.py     # cải tiến (a): Gemini zero-shot so với PhoBERT/SVM
│   ├── remote_assets.py     # cải tiến (b): tải mô hình + CSDL mẫu từ HF khi REMOTE_ASSETS=1
│   └── topic_nmf.py         # cải tiến (d): NMF, so sánh với BERTopic/LDA (không dùng trong app)
├── app/
│   ├── Home.py              # chạy: streamlit run app/Home.py (Trang chủ, nâng cấp 9/12)
│   ├── requirements.txt     # thư viện cho máy chủ Linux (Streamlit Cloud)
│   ├── common.py            # dùng chung: get_analyzer() / get_db() (st.cache_resource), màu cảm xúc, kiểu biểu đồ
│   ├── upload_utils.py      # đọc CSV/Excel tải lên, đoán cột, đọc số sao
│   └── pages/
│       ├── 1_Phan_tich_nhanh.py
│       ├── 2_Tai_du_lieu.py
│       ├── 3_Dashboard.py
│       └── 4_So_sanh.py
├── report/                  # CHỈ CÓ TRÊN MÁY (không lên git từ 20/12). BÁO CÁO ĐATN (19/12, mục 12.4): BaoCao_DATN.docx, build_report.py, diagrams.py,
│                            #   make_phu_luc.py, word_update.ps1, noi_dung/*.md (nội dung), figures/ (sơ đồ)
├── reports/
│   ├── figures/             # biểu đồ cho báo cáo (đã có: thong_ke_du_lieu, topic_coherence_k, bertopic_topic_sizes,
│   │                        #   bertopic_topic_words, svm_confusion_test, phobert_confusion_test, topic_coherence_k_3models,
│   │                        #   app_*.png chụp 8/12 – app_trang_chu là Trang chủ cũ, cần chụp lại)
│   ├── phobert/             # kết quả chi tiết PhoBERT từ Kaggle
│   ├── llm/                 # cải tiến (a): mẫu 200 câu, dự đoán 3 mô hình, F1 theo khía cạnh
│   ├── topic_k_grid.csv, topic_eval.csv, topics_bertopic.csv, topics_lda.csv   # mô hình chủ đề (topic_model.py)
│   ├── topic_nmf_k_grid.csv, topics_nmf.csv     # cải tiến (d)
│   ├── results.md           # bảng kết quả: DATA, TOPIC, ABSA_SVM, ABSA_PHOBERT, ABSA_LLM, DEPLOY, TOPIC_NMF
│   └── test_cases.md        # 62 ca kiểm thử + thời gian xử lý (Chương 3)
├── .env                     # HF_TOKEN, GEMINI_API_KEY — KHÔNG đưa lên git
├── requirements.txt         # ghi rõ phiên bản (pip freeze, Python 3.12)
└── .gitignore               # data/, models/, kaggle_upload/, .venv/, .env, __pycache__/, .ipynb_checkpoints/
```

## 8. Lịch 13 ngày

| Ngày | Việc | Đầu ra |
|---|---|---|
| 7–8/12 | `preprocess.py`; LDA và BERTopic trên `reviews_analysis.csv` | Bảng coherence/diversity, danh sách chủ đề có tên |
| 9/12 | TF-IDF + SVM trên UIT-ViSFD; khung Streamlit với mô hình giả | F1 theo khía cạnh; các trang chạy được |
| 9–11/12 | Notebook Kaggle fine-tune PhoBERT; dự đoán cho review điện thoại | Mô hình, `predictions_absa.csv`, F1 trên tập test |
| 12/12 | `inference.py` thật, `db.py`, trang Phân tích nhanh | Phân tích một review bằng PhoBERT |
| 13/12 | Trang Tải dữ liệu và Dashboard | |
| 14/12 | Trang So sánh, kiểm thử, ảnh chụp màn hình, triển khai nếu kịp | Demo hoàn chỉnh |
| 10–18/12 (song song) | Viết báo cáo | Bản nháp đầy đủ |
| 19–20/12 | Dự phòng, rà soát, slide, nộp bài | |

Nguyên tắc: phần nào xong thì viết luôn mục tương ứng trong báo cáo. (PhoBERT đã có kết quả từ 8/12, không cần mô hình dự phòng `visolex/phobert-absa-smartphone`.)

**Thực tế đến hết 8/12:** đã xong các việc ghi cho 7/12 đến 13/12 và trang So sánh (lịch 14/12). Báo cáo chưa viết chữ nào và đang **tạm hoãn** (chờ mẫu báo cáo của khoa). Trong lúc chờ, làm cải tiến tùy chọn ở mục 13.

**Thực tế 8–10/12:** làm cải tiến (a) 8/12, (b) và (c) 9/12, (d) 10/12. Đến hết 10/12 vẫn chưa nhận được mẫu báo cáo, nên báo cáo vẫn chưa viết. Lịch viết báo cáo (10–18/12) đã trễ; khi có mẫu cần ưu tiên báo cáo hơn cải tiến (e).

**Thực tế 19/12:** người dùng gửi mẫu của khoa và quyết định bỏ qua (e). Viết xong bản nháp báo cáo đầy đủ trong ngày (mục 12.4). Còn lại cho 20/12: người dùng điền trang bìa, duyệt nội dung, xuất PDF, làm slide.

## 9. Cấu trúc báo cáo (định hướng khởi nghiệp)

> **Đã thay bằng cấu trúc theo mẫu của khoa (19/12), xem mục 12.4.** Dàn ý dưới đây là bản lập 7/12 khi chưa có mẫu; giữ lại để tra nội dung định đưa vào. Câu về đạo đức dữ liệu ở cuối mục này đã đưa vào báo cáo (mục 3.2.1 của báo cáo).

- **Mở đầu:** vấn đề, mục tiêu, phạm vi, đóng góp.
- **Chương 1 – Phân tích thị trường và cơ hội:** người bán không đọc xuể review; quy mô TMĐT Việt Nam; đối thủ (Metric, YouNet, các công cụ social listening).
- **Chương 2 – Cơ sở công nghệ:** NLP tiếng Việt, LDA, BERTopic, PhoBERT, ABSA; các nghiên cứu liên quan.
- **Chương 3 – Phân tích, thiết kế và xây dựng hệ thống:** kiến trúc pipeline, dữ liệu, mô hình, giao diện. Hệ thống thiết kế độc lập với nguồn dữ liệu; khi triển khai thực tế sẽ kết nối API chính thức của các sàn (Shopee Open Platform, Lazada Open Platform).
- **Chương 4 – Thực nghiệm và đánh giá:** mô tả dữ liệu, so sánh LDA/BERTopic/NMF (mục `TOPIC`, `TOPIC_NMF`, hình `topic_coherence_k_3models.png`), so sánh SVM/PhoBERT (`ABSA_SVM`, `ABSA_PHOBERT`), so sánh với LLM zero-shot (`ABSA_LLM`), kết quả trên dữ liệu crawl, demo và triển khai (`DEPLOY`).
- **Chương 5 – Mô hình kinh doanh:** khách hàng mục tiêu (người bán online, thương hiệu nhỏ), Business Model Canvas, định giá gói thuê bao, chi phí vận hành (server, GPU), lộ trình phát triển.
- **Kết luận, hạn chế, hướng phát triển.**

Câu về đạo đức dữ liệu nên đưa vào báo cáo: *"Dữ liệu được thu thập từ website có chính sách robots.txt cho phép, tuân thủ giới hạn tốc độ truy cập, chỉ lấy nội dung công khai, không lưu thông tin cá nhân người đánh giá; các nền tảng không cho phép thu thập (Shopee, Tiki) không được sử dụng."*

## 10. Tài liệu tham khảo chính

1. Topic classification of Vietnamese product reviews in e-commerce using PhoBERT. Journal of Marketing Analytics (2025). Bài sát nhất: LDA/BERTopic cho kết quả kém trên review Shopee tiếng Việt, nhóm tác giả chuyển sang PhoBERT + Logistic Regression.
2. Phan et al. SA2SL (KSEM 2021). Bài gốc của UIT-ViSFD.
3. Dynamic topic modeling for aspect categorization in ABSA using BERTopic on hotel reviews. Procedia Computer Science (2026). Cùng khung BERTopic + ABSA + xu hướng.
4. Product Insights from Customer-Generated Data Using BERTopic and XLM-T: An Experiment on Turkish Reviews (2024).
5. Grootendorst, M. (2022). BERTopic: Neural topic modeling with a class-based TF-IDF procedure. arXiv:2203.05794.
6. Nguyen & Nguyen (2020). PhoBERT: Pre-trained language models for Vietnamese. Findings of EMNLP 2020.
7. Exploring the Power of Topic Modeling Techniques in Analyzing Customer Reviews: A Comparative Analysis. arXiv:2308.11520.

## 11. Quy ước làm việc

- Trả lời và viết chú thích code bằng tiếng Việt. Tên biến, tên hàm bằng tiếng Anh.
- Môi trường local: Python 3.12 trong `.venv`, Windows (xem mục 5.1). Chạy lệnh Python bằng `.venv` đã kích hoạt; cài thư viện mới thì cập nhật `requirements.txt`.
- Code phải chạy được với Python 3.12; không dùng cú pháp hay thư viện chỉ có ở 3.13.
- Đường dẫn file viết bằng `pathlib.Path`, đọc/ghi CSV với `encoding="utf-8-sig"` để mở được bằng Excel mà không lỗi tiếng Việt.
- Hạn chót là 20/12. Ưu tiên phần bắt buộc ở mục 2 và 6.1; không tự thêm tính năng ngoài phạm vi. Cải tiến tùy chọn chỉ làm những việc ở mục 13, theo thứ tự ưu tiên ở đó.
- **Mỗi cải tiến làm trên một nhánh git riêng; chỉ merge vào `main` sau khi chạy lại toàn bộ kiểm thử và mở thử ứng dụng** (quy tắc đầy đủ ở mục 13.1). Không commit thẳng lên `main` khi đang làm cải tiến.
- Chạy thử code trước khi báo xong. Với mô hình, in ra số liệu đánh giá và ghi vào `reports/results.md`.
- Không sửa dữ liệu trong `data/raw/`. Mọi thay đổi dữ liệu đi qua script trong `src/`.
- Mọi tiền xử lý văn bản phải gọi `src/preprocess.py`, không viết lại ở chỗ khác.
- Biểu đồ dùng cho báo cáo lưu vào `reports/figures/` (PNG, 200 dpi, chữ tiếng Việt có dấu).
- Không dùng dữ liệu từ nền tảng cấm thu thập (Shopee, Tiki), không lưu thông tin cá nhân người đánh giá.
- Xong một việc thì đánh dấu vào mục 12 và cập nhật các mục liên quan trong file này.
- **Push lên `main` = cập nhật bản demo trực tuyến** (Streamlit Cloud tự deploy lại). Thư viện mới phải thêm vào cả `requirements.txt` (gốc, Windows) lẫn `app/requirements.txt` (Linux, máy chủ), cùng phiên bản.
- PowerShell 5.1 không truyền nội dung commit qua stdin (`git commit -F -` lỗi): ghi message ra file tạm rồi `git commit -F <file>`. Không đặt hàm PowerShell tên `R` (trùng lệnh `Invoke-History`).

## 12. Việc cần làm

**Mô hình**
- [x] Tạo cấu trúc thư mục, `.venv` (Python 3.12), `.gitignore`, `.env`, `requirements.txt` theo mục 5.1; chạy `src/clean_data.py` ra 9.111 (xong 7/12)
- [x] `src/preprocess.py` (chuẩn hóa, teencode, tách từ underthesea) (xong 7/12, phiên bản 1.0)
- [x] LDA + BERTopic trên `reviews_analysis.csv`, tính coherence/diversity, lưu mô hình BERTopic (xong 7/12; BERTopic K=10 c_v 0,624, NPMI 0,083; LDA cùng K c_v 0,590 (0,5905), NPMI 0,039; chi tiết `reports/results.md`)
- [x] TF-IDF + SVM trên UIT-ViSFD (xong 7/12; test: Macro-F1 4 lớp 0,620, F1 phát hiện khía cạnh micro 0,851, F1 cảm xúc micro 0,734; chi tiết `reports/results.md`)
- [x] Chuẩn bị Kaggle: `src/prepare_kaggle.py` → `kaggle_upload/`; `notebooks/phobert_absa.ipynb`; `notebooks/HUONG_DAN_KAGGLE.md` (xong 7/12; đã chạy thử SMOKE trên CPU)
- [x] Chạy notebook trên Kaggle, đưa mô hình và kết quả vào dự án (xong 8/12; test Macro-F1 4 lớp 0,643 so với SVM 0,620; đã kiểm tra nạp trên máy local khớp 100%)
- [x] So sánh PhoBERT với Gemini zero-shot trên 200 câu test (xong 8/12, cải tiến a; mục `ABSA_LLM`)
- [x] NMF bổ sung vào so sánh mô hình chủ đề (xong 10/12, cải tiến d; mục `TOPIC_NMF`)

**Hệ thống**
- [x] `src/inference.py` dùng PhoBERT thật + BERTopic, có chế độ MOCK, `warmup()`, `--benchmark` (xong 8/12)
- [x] `src/db.py`: tạo bảng, nạp dữ liệu mẫu (đã nạp vào `data/app.db`), lưu/xóa theo nguồn, hàm truy vấn (xong 8/12)
- [x] Trang chủ `app/Home.py` + `app/common.py` (bản đơn giản 8/12; nâng cấp 9/12, cải tiến c)
- [x] Trang Phân tích nhanh (xong 8/12; AppTest: ví dụ, ô trống, chỉ emoji, "ok", không khía cạnh, review 522 token, MOCK)
- [x] Trang Tải dữ liệu (xong 8/12; kiểm thử ở mục 6.5)
- [x] Trang Dashboard, gồm "Vấn đề cần chú ý" (xong 8/12; AppTest các bộ lọc; đã xem ảnh biểu đồ nền sáng/tối)
- [x] Thay MOCK bằng PhoBERT thật (các trang gọi `ReviewAnalyzer()` qua `get_analyzer()`)
- [x] Trang So sánh (`app/pages/4_So_sanh.py`) (xong 8/12; AppTest `tests/test_compare_page.py`; đã chạy lại `tests/test_pages.py` sau khi chuyển hàm review tiêu biểu sang `common.py`)
- [x] Kiểm thử, đo thời gian: đã chạy, ghi `reports/test_cases.md` (xong 8/12; thêm `tests/test_upload_save.py`; thêm 7 ca Trang chủ 9/12, tổng 62 ca). Ảnh chụp từng trang: xem mục Báo cáo bên dưới.
- [x] Bản demo trực tuyến trên Streamlit Community Cloud: https://review-absa-data.streamlit.app/ (xong 9/12, cải tiến b; người dùng đã kiểm tra 4 mục ở 13.2 b)
- Các cải tiến tùy chọn (LLM zero-shot, bản demo trực tuyến, Trang chủ, NMF, đăng nhập): xem mục 13.

**Báo cáo** (tạm hoãn 8/12–18/12 chờ mẫu; nhận mẫu và viết bản nháp đầy đủ 19/12, mục 12.4. Danh sách dưới là theo dàn ý cũ ở mục 9; tên chương thật theo mẫu khoa ở mục 12.4)
- [x] Hình `reports/figures/thong_ke_du_lieu.png` cho mục Mô tả dữ liệu (mục 3.1) (xong 8/12, `src/data_stats.py`)
- [x] Ảnh chụp app cho báo cáo: dùng 4 ảnh chụp 8/12 (Phân tích nhanh, Tải dữ liệu, Dashboard, So sánh). Không dùng `app_trang_chu.png` (Trang chủ cũ). Chụp lại Trang chủ chỉ cần nếu muốn thêm ảnh này.
- [x] Thị trường, khách hàng, đối thủ, SWOT/PESTEL/Porter → Chương 1–2 của báo cáo (19/12)
- [x] Cơ sở lý thuyết → mục 2.4 (19/12)
- [x] Hệ thống: use case, kiến trúc, luồng, triển khai cloud, ERD theo mục 6.4 → Chương 3 (19/12)
- [x] Thực nghiệm (SVM/PhoBERT/LLM, LDA/BERTopic/NMF) → mục 3.3; kiểm thử, hiệu quả → Chương 4 (19/12)
- [x] Mô hình kinh doanh (Lean Startup, BMC, gói giá) → mục 4.4; lộ trình → mục 5.3 (19/12)
- [x] Tóm tắt, kết luận, tài liệu tham khảo (APA, 31 mục), phụ lục (19/12)
- [ ] Người dùng: điền trang bìa, duyệt, xuất PDF (mục 12.4)
- [ ] Slide bảo vệ (chưa làm)

### 12.1. Quyết định đã chốt trong phiên 7–10/12/2026

Không đổi các quyết định này nếu không có lý do mới.
1. **Dữ liệu cho Kaggle được tách từ sẵn trên máy** (`src/prepare_kaggle.py`). Notebook không cài underthesea, nên không thể lệch tiền xử lý.
2. **Kiến trúc PhoBERT:** `AutoModelForSequenceClassification` với 40 logit (10 khía cạnh × 4 lớp, logit `j*4 + c`), loss = trung bình CE của 10 khía cạnh. Máy local nạp bằng `from_pretrained` mà không cần lớp tự viết. Cắt ở 256 token, giữ phần đầu.
3. **Chọn checkpoint theo Macro-F1 4 lớp trên dev**; tập test chỉ chạy một lần. Đã chạy với `class_weight=None`. Không chạy lại với `"sqrt"`, vì kết quả đã hơn SVM.
4. **Giữ transformers 5.26.0 ở local** dù Kaggle dùng 5.20.2 (đã kiểm tra khớp 100%).
5. **Chủ đề cho 3.522 review mẫu lấy từ `topics_bertopic.csv`** (kết quả lúc huấn luyện). `inference.py` chỉ dùng cho review mới, vì dự đoán lại chỉ khớp khoảng 85% do UMAP `transform()` xấp xỉ.
6. **Embedding chủ đề khi dự đoán phải `normalize_embeddings=True`**, gọi thẳng SentenceTransformer bên trong; không dùng `m.embedding_model.embed()`.
7. **Schema DB:** `topic_id` ở bảng `reviews`; `predictions` chỉ lưu khía cạnh được nhắc (lớp 1–3). Phân biệt dữ liệu bằng cột `source`.
8. **Màu cảm xúc:** khen = xanh dương, chê = đỏ, trung tính = xám (mã màu ở mục 6.3). Không dùng xanh lá. Màu luôn kèm chữ. Trang So sánh dùng 2 màu phân loại riêng: máy A tím, máy B cam.
9. **Tên sản phẩm không tự gộp** (ví dụ "iPhone 14" và "iPhone 14 128GB" vẫn là 2 sản phẩm), vì có trường hợp là máy khác nhau thật ("Galaxy A16" và "A16 5G").
10. **Dashboard không nạp mô hình**: đọc tên/từ khóa chủ đề từ `reports/topics_bertopic.csv`, phiên bản mô hình từ `models/phobert-absa/label_config.json`. Bộ dữ liệu mẫu luôn đứng đầu danh sách.
11. **Trang Tải dữ liệu:** tối đa 5.000 dòng mỗi lần, chỉ nhận `.csv`/`.txt`/`.xlsx` (không `.xls`), dòng đầu phải là tên cột.
12. Thêm `classic_from_seg()` / `topic_from_seg()` vào `src/preprocess.py`. Kết quả giống hệt, nên giữ `PREPROCESS_VERSION = "1.0"`.
13. **Trang So sánh:** so tỷ lệ khen trong số lượt nhắc; ngưỡng 5 lượt nhắc mỗi máy; chênh từ 10 điểm phần trăm mới kết luận "hơn".
14. **Chốt phần lõi (8/12):** tag `v1.0-core`. Báo cáo tạm hoãn chờ mẫu của khoa; trong lúc chờ làm cải tiến tùy chọn (mục 13), mỗi cải tiến một nhánh.
15. **Cải tiến (a) dùng Gemini API bản miễn phí** (`gemini-3.5-flash-lite`, khóa `GEMINI_API_KEY` trong `.env`), không dùng API trả phí. Gọi lần lượt từng câu, cách nhau 6,5 giây. Kết quả ở mục 13.2 (a). LLM không đưa vào ứng dụng.
16. **Cải tiến (b) dùng Streamlit Community Cloud** (miễn phí, link giới hạn người xem), không dùng HF Spaces (chạy Streamlit/Docker cần gói trả phí). Mô hình + CSDL mẫu ở repo riêng tư `Rustle04/do-an-demo-assets` trên Hugging Face, tải khi `REMOTE_ASSETS=1` về đúng đường dẫn như máy local; máy local không đổi hành vi. Secrets trên Streamlit Cloud dùng token chỉ đọc riêng. Bản demo: https://review-absa-data.streamlit.app/, deploy từ `main`.
17. **Bản demo deploy từ nhánh `main`** (không từ nhánh tính năng): mọi cải tiến sau chỉ merge vào `main` khi đã kiểm thử xong, vì merge là bản demo đổi ngay. Tài nguyên trên Hugging Face chưa cố định phiên bản (`HF_ASSET_REVISION` chưa đặt); chỉ đặt khi cần giữ nguyên bản tài nguyên.
18. **Trang chủ (cải tiến c) không nạp mô hình:** ví dụ kết quả là kết quả thật của PhoBERT + BERTopic cho một câu, chạy một lần ngày 9/12 rồi ghi cứng vào `app/Home.py`; số độ chính xác ghi cứng theo `reports/results.md`. Đổi mô hình thì chạy lại câu ví dụ và sửa các hằng số `EXAMPLE_*`, `PHOBERT_*`. Liên kết tới trang con bằng `st.page_link("pages/…")` (giữ thư mục `pages/`, không chuyển sang `st.navigation`). Không thêm "điểm nổi bật từ dữ liệu mẫu" (người dùng chọn; Dashboard đã có).
19. **NMF (cải tiến d) chỉ để so sánh trong báo cáo, không đưa vào ứng dụng; hệ thống vẫn dùng BERTopic K = 10.** Script riêng `src/topic_nmf.py`, không chạy lại `src/topic_model.py`. Mất mát Frobenius cho cả dải K + một dòng KL ở K = 10 (người dùng chọn). Hình mới `topic_coherence_k_3models.png` (BERTopic xanh dương, LDA cam, NMF xanh ngọc `#00b894` – slot 3 của bảng dataviz, đã chạy `validate_palette.py`: đạt), hình cũ `topic_coherence_k.png` giữ nguyên.
20. **Báo cáo (19/12) làm theo phần I của mẫu khoa** ("Hướng dẫn Báo cáo ĐATN Định hướng KN ĐMST năm 2026"), không theo dàn ý cũ ở mục 9. Tên đề tài trên bìa dùng **tên đã đăng ký** ("Phân tích chủ đề và cảm xúc theo khía cạnh từ đánh giá sản phẩm tiếng Việt"), vì đổi tên phải hỏi thầy (mục 1). Nội dung viết bằng Markdown trong `report/noi_dung/`, tạo file Word bằng script (python-docx), không soạn tay trong Word. Phần thử nghiệm với người dùng ghi trung thực là **chưa có phản hồi của người bán thật**; hiệu quả tính bằng ước tính có ghi rõ giả định (tốc độ đọc 200 từ/phút, Brysbaert 2019). Gói giá ở mục 4.4 là **đề xuất**, ghi rõ sẽ điều chỉnh sau khi phỏng vấn người bán.

### 12.2. Lỗi đã biết và việc còn dở

- **Lỗi của mô hình (dùng làm ví dụ phân tích lỗi trong Chương 4):**
  - "giá hơi cao" bị dự đoán là PRICE **tích cực** (độ tin cậy 42%).
  - STORAGE gần như không bao giờ được dự đoán (F1 phát hiện 0,069 trên test; 0 lượt trên 3.522 review crawl).
  - Lớp Trung tính gần như chỉ xuất hiện ở PRICE/CAMERA.
  - "Mình mua hôm qua." được gán chủ đề "Bảo hành, đổi trả" (chủ đề cho câu ngắn kém tin cậy).
  - Review dài toàn lời khen về pin, màn hình, camera được gán chủ đề "Pin: nóng, tụt nhanh": BERTopic gom theo từ ngữ ("pin"), không theo cảm xúc; khen/chê do ABSA quyết định.
- **Giới hạn của trang Tải dữ liệu:**
  - File CSV không có dòng tiêu đề sẽ mất dòng đầu (bị coi là tiêu đề). Ô tải file đã ghi hướng dẫn.
  - Số sao lẻ như "4,5" được làm tròn thành 4.
- **Triển khai:** bản demo trên Streamlit Cloud chỉ có RAM khoảng 2,7 GB (app cần khoảng 1,8 GB theo đo trên máy local; lần kiểm tra 9/12 không gặp lỗi vượt giới hạn, nhưng Streamlit Cloud không cho xem số RAM thật), ngủ sau 12 giờ không truy cập (người xem bấm đánh thức, chờ tải lại mô hình vài phút), SQLite không bền (dữ liệu tải lên mất khi app khởi động lại). Trước buổi bảo vệ nên mở link trước để đánh thức app. `models/bertopic/` không chứa trọng số embedding. Trên máy mới cần mạng để tải khoảng 540 MB `bkai-foundation-models/vietnamese-bi-encoder` ở lần nạp đầu.
- **Chưa có:** PDF của báo cáo (phải xuất tay trong Word), thông tin trang bìa (chữ giữ chỗ), slide. Phản hồi của người bán thật: chưa có, báo cáo đã ghi rõ là hạn chế (mục 4.2, 5.2 của báo cáo); không được bịa số liệu phỏng vấn.
- **Trang chủ ghi cứng kết quả mô hình:** nếu sau này huấn luyện lại PhoBERT hoặc BERTopic, ví dụ kết quả và số độ chính xác trên Trang chủ sẽ không còn đúng. Khi đó chạy lại câu `EXAMPLE_TEXT` bằng `ReviewAnalyzer().analyze()` và sửa các hằng số ở đầu `app/Home.py` (quyết định 18). `tests/test_home_page.py` (ca TC-08) kiểm tra mục "Về mô hình" có đúng chuỗi "0,643" và "0,620", nên cũng phải sửa theo.
- File `phobert_absa_output.zip` đã được xóa khỏi thư mục gốc (nội dung đã giải nén vào dự án). Muốn có bản sao lưu thì tải lại từ Output của notebook trên Kaggle.

### 12.3. Việc tiếp theo, theo thứ tự

0. **(19/12) Báo cáo:** bản nháp đã xong (mục 12.4). Việc tiếp theo, nếu người dùng yêu cầu: sửa nội dung theo góp ý, điền trang bìa, làm slide bảo vệ. Sửa nội dung thì sửa file `report/noi_dung/*.md` rồi tạo lại file Word (mục 12.4), **không** sửa thẳng trong `.docx` (lần tạo lại sau sẽ ghi đè).
1. **Cải tiến tùy chọn ở mục 13**, theo thứ tự a → e, mỗi việc một nhánh git.
   - **(e) Đăng nhập đơn giản: tạm bỏ qua** (người dùng quyết định 19/12). Không làm trừ khi người dùng yêu cầu lại. Kế hoạch đã nêu 19/12 ghi ở mục 13.2 (e).
   - Lưu ý cho (e) trên bản demo: SQLite trên Streamlit Cloud không bền, nên tài khoản tạo trên bản demo sẽ mất khi app khởi động lại hoặc ngủ (mục 12.2).
   - (d) xong 10/12: NMF, merge vào `main` (commit `9eaec8a`; không đổi giao diện). Lần chạy lại kiểm thử 10/12: mọi kiểm thử đạt (thêm `tests/test_topic_nmf.py`, 12 ca); mở app headless, 5 trang chạy được, ví dụ ở Phân tích nhanh ra kết quả.
   - (c) xong 9/12: Trang chủ mới, merge vào `main` (commit `6db2b28`; bản demo tự cập nhật, người dùng đã xem ngày 10/12: ổn). Lần chạy lại kiểm thử 9/12: mọi kiểm thử đạt (thêm `tests/test_home_page.py`, 15 ca).
   - (b) xong 9/12: code merge (commit `2ed92a6`), người dùng deploy tại https://review-absa-data.streamlit.app/ và xác nhận cả 4 mục kiểm tra đều ổn. Lần chạy lại kiểm thử 9/12: mọi kiểm thử đạt; benchmark 1.000 review 100,5 giây.
   - (a) xong 8/12. Lần chạy lại kiểm thử 8/12 sau (a): mọi kiểm thử đạt. Riêng benchmark 1.000 review đo được 106,6 giây (trước đây 94–97 giây), vì lúc đó máy đang chạy song song lượt gọi Gemini.
2. **Khi người dùng gửi mẫu báo cáo của khoa** (ĐÃ LÀM 19/12, xem mục 12.4; giữ lại ghi chú gốc dưới đây để tra):
   - Chụp ảnh từng trang (chụp tay trong trình duyệt) vào `reports/figures/app_*.png`: trang chủ, phân tích nhanh (có kết quả), tải dữ liệu (sau khi phân tích), dashboard (toàn trang và từng biểu đồ), so sánh. Đã có bản chụp 8/12 của cả 5 trang; **bắt buộc chụp lại `app_trang_chu.png`** (Trang chủ đã nâng cấp 9/12), các trang khác chỉ chụp lại nếu muốn ảnh đẹp hơn. Trang Tải dữ liệu: tải lên `data/demo/review_shop_mau.xlsx` (210 review, phân tích khoảng 20–30 giây), lưu, chụp, rồi xóa bộ dữ liệu ở cuối trang.
   - Viết báo cáo **theo đúng mẫu của khoa**. Thứ tự gợi ý: Chương 4 (số liệu đã đủ trong `reports/results.md`, `reports/phobert/`) → Chương 3 (sơ đồ + ERD + ảnh + `reports/test_cases.md`) → Chương 2 → Chương 1 → Chương 5 → Mở đầu/Kết luận/Tài liệu tham khảo → slide. Đưa câu về đạo đức dữ liệu ở mục 9 vào báo cáo. Đưa kết quả các cải tiến đã làm vào báo cáo: so sánh LLM (`ABSA_LLM`) và NMF (`TOPIC_NMF`, hình `topic_coherence_k_3models.png`) vào Chương 4; bản demo trực tuyến (`DEPLOY`) và Trang chủ vào Chương 3. Cách đọc kết quả đã viết sẵn ở mục 13.2 (a) và (d).


### 12.4. Báo cáo ĐATN (viết 19/12/2026)

**Mẫu của khoa:** "Hướng dẫn Báo cáo ĐATN Định hướng KN ĐMST năm 2026" (Trường ĐH CNTT&TT Việt – Hàn, Phòng KHCN&HTQT), người dùng gửi dạng PDF trong chat 19/12 (không lưu trong dự án). **Dùng phần I** (Khoa KHMT, Khoa KTMT&ĐT). Yêu cầu của phần I và kết quả đo trên bản 19/12 (đếm bằng `report/word_update.ps1`):

| Phần (theo mẫu) | Giới hạn của mẫu | Bản 19/12 |
|---|---|---|
| Trang tiêu đề | 1 trang | 1 (khung viền đôi, chỉ trang này có viền) |
| Tóm tắt (summary, methodology, findings, recommendations) | 1 trang | 1 (Vấn đề / Giải pháp / Phương pháp / Kết quả / Kiến nghị) |
| Trang nội dung: mục lục (đánh số 1.1.1), danh mục bảng, danh mục hình | ≤ 5 trang | 4 (mục lục 2, bảng + hình 1, từ viết tắt 1) |
| Ch1 Giới thiệu: lý do (bối cảnh chuyển đổi số, vấn đề thực tiễn, nhu cầu thị trường, xu hướng công nghệ), mục tiêu tổng quát/cụ thể, đóng góp, phạm vi (người dùng, công nghệ, giới hạn, môi trường triển khai), ý nghĩa thực tiễn | 5–7 trang | 6 (tr. 1–6) |
| Ch2 Tổng quan tài liệu và cơ sở lý thuyết: tổng quan lĩnh vực, khảo sát thị trường, so sánh sản phẩm, SWOT/PESTEL/Porter, yêu cầu hệ thống, cơ sở lý thuyết | ≤ 25 trang | 11 (tr. 7–17) |
| Ch3 Thiết kế và phát triển sản phẩm: kiến trúc, CSDL, chức năng, UI/UX, công nghệ, MVP | ≤ 25 trang | 15 (tr. 18–32) |
| Ch4 Triển khai và mô hình kinh doanh: kết quả triển khai, demo, case study, thử nghiệm, hiệu quả, Lean Startup/BMC | ≤ 5 trang | 5 (tr. 33–37) |
| Ch5 Kết luận, kiến nghị, Product Roadmap | ≤ 5 trang | 3 (tr. 38–40) |
| Tài liệu tham khảo (APA) | ≤ 3 trang | 3 (31 tài liệu) |
| Phụ lục | ≤ 10 trang | 5 |
| Tổng | ≤ 100 trang | 54 (phần đầu 6 trang số La Mã + 48 trang số Ả Rập) |

**Nội dung từng chương** (đề mục cấp 2):
- Ch1: 1.1 Lý do chọn đề tài (1.1.1–1.1.4), 1.2 Mục tiêu (tổng quát, cụ thể, đóng góp), 1.3 Đối tượng và phạm vi (4 mục), 1.4 Ý nghĩa thực tiễn, 1.5 Bố cục.
- Ch2: 2.1 Tổng quan lĩnh vực (Bảng 2.1 số liệu thị trường TMĐT 2025); 2.2 Khảo sát nhu cầu (số liệu từ CSDL mẫu: 24% review 4–5 sao vẫn có lời chê theo mô hình), Bảng 2.2 so sánh sản phẩm (Metric, YouNet, Brand24, Amazon "Customers say", SA2SL…), Bảng 2.3 SWOT, 2.4 PESTEL, 2.5 Porter; 2.3 Yêu cầu hệ thống (Hình 2.1 use case, Bảng 2.6 yêu cầu F1–F9, phi chức năng); 2.4 Cơ sở lý thuyết (tiền xử lý tiếng Việt, TF-IDF/embedding, Transformer/PhoBERT, ABSA, LDA/NMF/BERTopic, LLM zero-shot, độ đo có công thức, Bảng 2.7 nghiên cứu liên quan); 2.5 Tiểu kết.
- Ch3: 3.1 Kiến trúc (Hình 3.1 kiến trúc 3 lớp, 3.2 luồng xử lý một review, 3.3 triển khai cloud); 3.2 Dữ liệu (câu đạo đức dữ liệu ở 3.2.1; Bảng 3.1 các bước làm sạch, Bảng 3.2, Hình 3.4 `thong_ke_du_lieu.png`, UIT-ViSFD, tiền xử lý); 3.3 Mô hình (Hình 3.5 quy trình; 3.3.1 chủ đề: Hình 3.6 `topic_coherence_k_3models.png`, Bảng 3.3 ba mô hình ở K = 10, Bảng 3.4 mười chủ đề; 3.3.2 ABSA: Hình 3.7 PhoBERT đa nhiệm, Bảng 3.5 SVM với PhoBERT, Hình 3.8 ma trận nhầm lẫn; 3.3.3 Bảng 3.6 so sánh LLM; 3.3.4 lựa chọn mô hình); 3.4 CSDL (Hình 3.9 ERD đúng schema mục 6.4); 3.5 Chức năng và giao diện (Bảng 3.7, nguyên tắc UI/UX gồm màu cho người mù màu, Hình 3.10 trang Phân tích nhanh); 3.6 Công nghệ (Bảng 3.8); 3.7 MVP.
- Ch4: 4.1 Kết quả triển khai (bản demo; tình huống sử dụng với `data/demo/review_shop_mau.xlsx` 210 review: 41 giây, 183 review có khía cạnh, 99 review có lời chê, sao TB 3,7, 47% có lời chê, Pin 39 chê/14 khen, Tính năng 25 chê/4 khen; Hình 4.1 `app_tai_du_lieu.png`, Hình 4.2 `app_dashboard.png`; so sánh iPhone 13 với Redmi Note 13); 4.2 Thử nghiệm (Bảng 4.1 tổng hợp 62/62 ca; thời gian xử lý; nói rõ chưa có phản hồi người bán thật); 4.3 Hiệu quả (3.522 review = 92.652 từ, đọc 200 từ/phút khoảng 7,7 giờ so với hệ thống khoảng 5,5 phút, nhanh hơn khoảng 80 lần; năng lực khoảng 38.000 review/giờ trên CPU 6 nhân); 4.4 Lean Startup, Bảng 4.2 Business Model Canvas, gói giá đề xuất (Miễn phí 300 review/tháng; Cơ bản khoảng 99.000 đ/tháng; Chuyên nghiệp khoảng 299.000 đ/tháng; Doanh nghiệp).
- Ch5: 5.1 Kết quả; 5.2 Giá trị đổi mới, tính ứng dụng, hạn chế; 5.3 Bảng 5.1 lộ trình sản phẩm + kiến nghị.
- Phụ lục (sinh tự động bằng `make_phu_luc.py`): A. 62 ca kiểm thử (Bảng A.1–A.8, từ `reports/test_cases.md`); B. Bảng B.1 F1 theo khía cạnh SVM với PhoBERT (từ `reports/results.md`); C. Hình C.1 trang So sánh (`app_so_sanh.png`); D. Mã nguồn và cách chạy.
- Tổng cộng 27 bảng, 14 hình. Số liệu lấy từ `reports/results.md`, `reports/test_cases.md`, CSDL mẫu; tài liệu tham khảo đã tra lại (SA2SL: Phan et al., KSEM 2021, tr. 647–658; Nguyen, T. Q. G. 2025, *Journal of Marketing Analytics* 13(2), 371–385).

**File** (thư mục `report/`; **từ 20/12 chỉ có trên máy, không có trên git**, bản sao lưu ở `D:\do-an-backup\local-only-20261220\report`; bảng dưới mô tả bản 19/12, thư mục trên máy có thể đã thêm file sau đó):

| File | Vai trò |
|---|---|
| `noi_dung/00_tom_tat.md`, `00_viet_tat.md`, `01_chuong1.md` … `05_chuong5.md`, `90_tai_lieu.md`, `95_phu_luc.md` | **Nội dung báo cáo** (Markdown). Sửa nội dung thì sửa ở đây. `95_phu_luc.md` do `make_phu_luc.py` sinh ra, không sửa tay |
| `build_report.py` | Markdown → `BaoCao_DATN.docx` (python-docx). Trang bìa lấy từ dict `COVER` ở đầu file. Định dạng: A4, lề trên/dưới 2 cm, trái 3 cm, phải 2 cm; Times New Roman 13, giãn dòng 1,3, đoạn thân bài thụt 1 cm (kiểu `NoiDung`); H1 15 pt căn giữa, sang trang mới; H2 13,5 đậm; H3 13 đậm nghiêng; chú thích bảng (`ChuThichBang`, đặt trên bảng) và hình (`ChuThichHinh`, đặt dưới hình) 12 nghiêng; chữ trong bảng 11 (`BangChu`), dòng tiêu đề bảng tô nền và lặp lại khi bảng sang trang. Ba section: bìa (không số trang, có khung viền), phần đầu (số La Mã: tóm tắt, mục lục, danh mục bảng + hình chung một trang, từ viết tắt), phần chính (số Ả Rập). Mục lục là trường `TOC \o "1-3"`; danh mục bảng/hình là trường `TOC \t "ChuThichBang" \c` / `TOC \t "ChuThichHinh" \c` (lập theo kiểu đoạn; cách dùng trường `SEQ` + `TOC \c "Bang"` đã thử, Word không nhận). Tham số tùy chọn: đường dẫn file ra (`python report/build_report.py <file.docx>`) |
| Cú pháp Markdown mà `build_report.py` hiểu | `#`/`##`/`###` (đề mục vào mục lục); `# !TIÊU ĐỀ` (tiêu đề không vào mục lục); `Table: Bảng x.y. Tên {w=3,5,…}` đặt ngay trên bảng pipe (độ rộng cột tính bằng cm; `Table: {w=…}` không có chữ = bảng không đánh số, không vào danh mục); `<br>` xuống dòng trong ô; dòng mà mọi ô đều `**đậm**` được tô nền như dòng tiêu đề (dùng cho SWOT); `![Hình x.y. Tên](đường/dẫn.png){w=15}`; `$$…$$` công thức; `- ` và `  - ` danh sách; `**`, `*`, `` ` ``; `\pagebreak` |
| `diagrams.py` | Vẽ 7 sơ đồ bằng matplotlib vào `report/figures/`: `kien_truc_he_thong`, `luong_xu_ly`, `trien_khai_cloud`, `use_case`, `erd` (đúng schema mục 6.4), `quy_trinh_mo_hinh`, `phobert_da_nhiem` (máy không có graphviz) |
| `make_phu_luc.py` | Sinh `noi_dung/95_phu_luc.md` từ `reports/test_cases.md` và `reports/results.md` |
| `word_update.ps1` | Mở file bằng Microsoft Word (COM, ẩn): cập nhật mọi trường (mục lục, danh mục bảng/hình), lưu, in số trang từng chương. Làm trên bản sao trong `%TEMP%` rồi chép đè lại, vì nếu cạnh file còn file khóa `~$…` (Word bị dừng giữa chừng) thì Word ẩn hiện hộp thoại "File in use" và treo. Tham số `-Docx <file>`. File lưu dạng UTF-8 có BOM (PowerShell 5.1 đọc file không BOM theo ANSI, hỏng tiếng Việt). **Không xuất PDF**: `ExportAsFixedFormat` và `SaveAs2(…, 17)` đều treo trên máy này |
| `BaoCao_DATN.docx` | Kết quả (khoảng 2,4 MB) |

**Tạo lại báo cáo** (PowerShell, từ thư mục gốc, đã kích hoạt `.venv`, `$env:PYTHONIOENCODING="utf-8"`):
```powershell
python report/diagrams.py          # chỉ khi sửa sơ đồ
python report/make_phu_luc.py      # chỉ khi reports/test_cases.md hoặc results.md đổi
python report/build_report.py      # Markdown → report/BaoCao_DATN.docx (mục lục chưa có số trang)
powershell -ExecutionPolicy Bypass -File report\word_update.ps1   # điền mục lục, danh mục, in số trang
```
- Phải **đóng file `BaoCao_DATN.docx` trong Word** trước khi chạy `build_report.py` (nếu không: `PermissionError`). Không chạy được Word thì mở file bằng Word, Ctrl+A rồi F9 để cập nhật mục lục và danh mục.
- Khi gọi `word_update.ps1` từ một tiến trình tự động: bọc trong `Start-Job` + `Wait-Job -Timeout 180`; quá giờ thì chỉ dừng các `WINWORD` do mình mở (so `StartTime`), **không** dừng cửa sổ Word người dùng đang mở.
- Kiểm tra trực quan: chụp từng trang thành PNG qua Word COM (`ActiveWindow.Panes(1).Pages(i).EnhMetaFileBits`, script tạm, không có trên git). Ảnh EMF không hiện màu tô nền của các dòng thân bảng; XML vẫn đúng.
- **Lỗi đã gặp:** (1) python-docx `add_section()` chép `sectPr` của section trước, nên khung viền bìa phải xóa ở `doc.sections[1:]` **sau khi** dựng xong; (2) PowerShell 5.1 phải có `param()` là lệnh đầu tiên của script.

**Việc người dùng phải tự làm** (cần thông tin hoặc thao tác của chính người làm đồ án):
1. Điền trang bìa: họ tên, MSSV, lớp, học vị + họ tên GVHD. Đang là chữ giữ chỗ `[Họ và tên sinh viên]`, `[Mã số sinh viên]`, `[Lớp]`, `[Học vị, họ và tên GVHD]` trong dict `COVER` ở đầu `build_report.py`. Sửa ở đó rồi tạo lại file, hoặc sửa thẳng trong Word (nhưng sẽ mất nếu tạo lại).
2. Kiểm tra tên trường/khoa trên bìa ("ĐẠI HỌC ĐÀ NẴNG / TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG VIỆT – HÀN / KHOA KHOA HỌC MÁY TÍNH", "KHÓA LUẬN TỐT NGHIỆP / ĐỊNH HƯỚNG KHỞI NGHIỆP VÀ ĐỔI MỚI SÁNG TẠO") với yêu cầu của khoa; mẫu phần I không quy định chi tiết trang bìa.
3. Xuất PDF trong Word (File → Save As → PDF) sau khi đã cập nhật mục lục.
4. Đọc duyệt nội dung, nhất là các số liệu thị trường (Metric 2026, e-Conomy SEA 2025) và gói giá đề xuất.
5. Slide bảo vệ: chưa làm.

## 13. Cải tiến tùy chọn (làm trong lúc chờ mẫu báo cáo)

### 13.0. Yêu cầu của người dùng cho phần cải tiến (đặt 8/12, vẫn áp dụng)

Làm phần cải tiến tùy chọn theo thứ tự ưu tiên, **mỗi lần một mục**:
- **Trước khi làm, nêu ngắn gọn kế hoạch và những gì cần người dùng cung cấp** (API key, tài khoản…), **chờ người dùng đồng ý rồi mới làm.**
- Mỗi cải tiến làm trên một nhánh git riêng.
- Không sửa logic của phần lõi trừ khi bắt buộc; nếu bắt buộc thì báo trước.
- Làm xong mỗi mục: chạy lại tests, chạy thử app, ghi kết quả vào `reports/results.md`, cập nhật tài liệu dự án, merge vào `main` và push lên GitHub.
- Trước khi dừng giữa chừng: cập nhật tài liệu dự án, commit, push.

### 13.1. Quy tắc bắt buộc cho mọi cải tiến

1. **Mỗi cải tiến một nhánh riêng**, tách từ `main` mới nhất:
   ```powershell
   git switch main; git pull
   git switch -c feat/<ten-ngan>        # ví dụ feat/llm-zero-shot, feat/deploy-cloud, feat/home-page, feat/nmf, feat/login
   ```
   Có thể push nhánh lên `origin` để sao lưu. Không commit thẳng lên `main`.
2. **Không được làm hỏng chức năng đang chạy.** Cụ thể:
   - Không đổi thứ tự khía cạnh/lớp trong `label_config.json`, không sửa `src/preprocess.py` (đổi thì lệch `PREPROCESS_VERSION`, mô hình báo lỗi).
   - Không huấn luyện lại hay ghi đè `models/phobert-absa/`, `models/bertopic/`, `data/processed/topics_bertopic.csv`, `predictions_absa.csv`.
   - Schema DB chỉ được **thêm** (cột có giá trị mặc định, bảng mới), phải chạy được với `data/app.db` cũ; không xóa/đổi tên cột.
   - Mục mới trong `reports/results.md` ghi bằng `write_results_section()` với tên mục riêng, không sửa mục cũ.
   - Thư viện mới: cài vào `.venv`, cập nhật `requirements.txt`, kiểm tra `pip check`. Nếu ứng dụng (`app/`, `src/` mà app import) dùng thư viện đó thì thêm cả vào `app/requirements.txt` (cùng phiên bản) và kiểm tra có wheel Linux: `pip install --dry-run --ignore-installed --platform manylinux_2_28_x86_64 --platform manylinux_2_17_x86_64 --platform manylinux2014_x86_64 --platform linux_x86_64 --python-version 3.12 --implementation cp --only-binary=:all: --target <thư mục tạm> -r app/requirements.txt`. Khóa API để trong `.env`, không bao giờ commit.
   - Không sửa `src/remote_assets.py` và đoạn đọc Secrets / tải tài nguyên ở đầu `app/common.py` nếu không cần; nếu sửa thì chạy `python tests/test_remote_assets.py --online`.
3. **Làm xong, trước khi merge:**
   - Chạy lại **toàn bộ** lệnh kiểm thử ở mục 0; tất cả phải đạt như trước. Thêm script kiểm thử cho phần mới vào `tests/` và `tests/README.md`.
   - Chạy `streamlit run app/Home.py`, mở lần lượt cả 5 trang (và trang mới nếu có), bấm thử một ví dụ ở Phân tích nhanh, xem Dashboard và So sánh; terminal không có lỗi/cảnh báo mới.
   - Cập nhật tài liệu dự án ngay trên nhánh đó (đánh dấu mục 13.2, ghi quyết định mới).
   - Nếu cải tiến đổi giao diện: sau khi merge và push, Streamlit Cloud tự cập nhật bản demo (https://review-absa-data.streamlit.app/); mở link bằng tài khoản được mời để kiểm tra (app riêng tư). Nếu deploy lỗi: người dùng xem log ở *Manage app* và gửi lại.
4. **Merge rồi đẩy lên:**
   ```powershell
   git switch main; git merge --no-ff feat/<ten-ngan>
   git push origin main
   ```
   Nếu cải tiến không đạt hoặc bỏ dở: giữ nguyên nhánh, không merge. Muốn quay về bản lõi: `git checkout v1.0-core`.

### 13.2. Danh sách cải tiến, theo thứ tự ưu tiên

- [x] **a) So sánh PhoBERT với LLM zero-shot (Gemini, bản miễn phí)** trên 200 câu test của ViSFD: độ chính xác, thời gian, chi phí. Nhánh `feat/llm-zero-shot`. **Xong 8/12, đã merge vào `main`.**
  - **Kết quả (200 câu, mục `ABSA_LLM` trong `reports/results.md`):**

    | | Gemini 3.5 Flash-Lite | PhoBERT | SVM |
    |---|---|---|---|
    | Macro-F1 4 lớp | **0,704** | 0,649 | 0,572 |
    | F1 phát hiện micro | 0,882 | **0,903** | 0,830 |
    | F1 cảm xúc micro | 0,771 | **0,809** | 0,695 |
    | Đúng cả 10 khía cạnh | 0,310 | **0,430** | 0,230 |
    | Thời gian mỗi câu (trung vị) | 1,26 giây (P90 14,7 giây) | khoảng 70–80 ms (CPU) | khoảng 10 ms |

  - Chi phí: 0 USD (bản miễn phí); quy đổi theo giá trả phí 0,07 USD / 200 câu, khoảng 0,36 USD / 1.000 review. 516 token vào, 80 token ra mỗi câu; không dùng thinking. Không có JSON lỗi. Có 49 lần lỗi 503 (máy chủ quá tải), đều thử lại thành công; không gặp lỗi 429. Chạy 200 câu mất khoảng 30 phút.
  - **Cách đọc kết quả (dùng cho Chương 4):** LLM thắng ở Macro-F1 4 lớp nhờ các khía cạnh hiếm (STORAGE 0,754 so với PhoBERT 0,296). PhoBERT thắng ở các độ đo micro và đúng cả câu. LLM gán thừa khía cạnh (precision 0,829, recall 0,943; GENERAL thừa 34 câu) và yếu ở lớp Trung tính: 24/28 câu PRICE Trung tính bị LLM gán Khen. Đó là các câu kiểu "tốt trong tầm giá", mà ViSFD quy ước là Trung tính. Kết luận: PhoBERT vẫn dùng cho hệ thống; LLM ghi vào hướng phát triển (gán nhãn nháp, few-shot).
  - Mục cũ trong `results.md` không đổi (diff chỉ thêm dòng).
  - **Đã chốt 8/12: dùng Gemini API bản miễn phí** (người dùng chọn Gemini). Khóa `GEMINI_API_KEY` trong `.env`. Thư viện `google-genai` 3.8.0 (đã cài, đã cập nhật `requirements.txt`, `pip check` sạch).
  - **Mô hình: `gemini-3.5-flash-lite`** (tra trang Models/Pricing của Google ngày 8/12/2026). Lý do: miễn phí, bản Stable, Google khuyên dùng cho dự án mới; nhóm Flash-Lite có hạn mức ngày cao nhất trong các mô hình văn bản miễn phí. Các mô hình Flash (`gemini-3.8-flash`…) chỉ khoảng 20 lần/ngày, nên 200 câu sẽ mất 10 ngày. Đổi mô hình bằng `--model`.
  - **Giới hạn bản miễn phí:** Google **không công bố** số RPM/RPD cho mô hình văn bản; số thật của project xem ở https://aistudio.google.com/rate-limit. Các nguồn bên thứ ba (10–11/2026) ghi Flash-Lite khoảng 10–15 lần/phút, 500 lần/ngày. RPD reset lúc 0 giờ giờ Thái Bình Dương. Hạn mức tính theo project, không theo khóa.
  - **Chờ giữa các lần gọi:** mặc định cách nhau tối thiểu **6,5 giây** (khoảng 9 lần/phút, dưới mức thấp nhất 10 RPM; chỉnh bằng `--delay`). 200 câu mất khoảng 22 phút. Gặp lỗi 429 thì script chờ theo `retryDelay` của máy chủ, thử lại tối đa 5 lần, và in hạn mức bị vượt (`quotaId`, `quotaValue`). Vượt hạn mức **ngày** thì dừng; chạy lại hôm sau sẽ tiếp tục từ cache.
  - **Mẫu:** 200 câu phân tầng (seed 42). Mỗi khía cạnh có ít nhất 15 câu nhắc (STORAGE 16 câu) và ít nhất 3 câu Trung tính nếu có; phần còn lại lấy ngẫu nhiên. Danh sách lưu ở `reports/llm/sample_ids.csv`. Phân bố mẫu khác toàn tập test, nên số đo chỉ dùng để so 3 mô hình với nhau.
  - **Cách gọi:** LLM nhận câu gốc, chưa tách từ. Zero-shot: prompt chỉ có định nghĩa 10 khía cạnh và 4 lớp, không có ví dụ (`PROMPT_VERSION` 1.0). Đầu ra ép theo JSON schema (`response_json_schema`, enum 4 lớp). Phản hồi thô lưu cache ở `data/processed/llm_cache/<mô hình>/<index>.json`; cache đổi phiên bản prompt thì bị bỏ qua. Câu trả JSON lỗi được đếm và tính là "không khía cạnh nào".
  - **Chấm điểm:** LLM, PhoBERT (`ReviewAnalyzer(use_topic=False)`, CPU, từng câu) và SVM chấm bằng cùng `evaluate()` trên đúng 200 câu. Kèm kiểm tra PhoBERT local khớp `reports/phobert/test_predictions.csv`. Đo thời gian mỗi câu, token vào/ra/thinking; chi phí = 0 USD ở bản miễn phí, kèm số quy đổi theo giá bản trả phí (`gemini-3.5-flash-lite`: 0,30 USD / 1 triệu token vào, 2,50 USD / 1 triệu token ra, tra 8/12/2026).
  - **Dữ liệu gửi đi:** bản miễn phí cho phép Google dùng nội dung để cải thiện sản phẩm. Chỉ gửi câu của UIT-ViSFD (dữ liệu công khai), không gửi dữ liệu crawl hay dữ liệu người bán.
  - **Lệnh:** `python src/llm_zero_shot.py --sample` (in mẫu); `--run --limit 5` (chạy thử); `--run` (chạy tiếp mọi câu chưa có cache); `--score` (chấm, ghi `reports/llm/llm_predictions.csv`, `llm_per_aspect.csv`); `--score --write` (ghi mục `ABSA_LLM` vào `reports/results.md`, chỉ khi đủ 200 câu). `--score` chỉ đọc cache, không gọi API, nên chạy lại được bất cứ lúc nào (cache ở `data/processed/llm_cache/`, không có trên git; mất cache thì phải gọi lại API). Kiểm thử không gọi API: `python tests/test_llm_zero_shot.py` (19 ca, đạt).
  - Kết quả dùng cho bảng so sánh ở Chương 4. Không đưa LLM vào ứng dụng.
- [x] **b) Triển khai bản demo trực tuyến — Streamlit Community Cloud** (đổi từ Hugging Face Spaces, xem lý do bên dưới). Nhánh `feat/deploy-cloud`. **Xong 9/12: code đã merge vào `main` (commit `2ed92a6`), đã deploy tại https://review-absa-data.streamlit.app/ và người dùng đã kiểm tra.**
  - **Vì sao không dùng HF Spaces (tra 9/12/2026):** tài liệu HF ghi "Gradio and Docker Spaces run on compute and require a paid plan to create" (PRO 9 USD/tháng). Streamlit không còn là SDK riêng, phải chạy qua Docker; tài khoản miễn phí chỉ có Space tĩnh hoặc Gradio trên ZeroGPU. **Người dùng chọn phương án A: Streamlit Community Cloud (miễn phí), link giới hạn người xem.** Dự phòng: HF Spaces Docker + PRO (16 GB RAM), hoặc chạy trên máy + Cloudflare Tunnel cho buổi bảo vệ.
  - **Giới hạn Streamlit Cloud** (trang Status, "approximately", tháng 2/2024): RAM 690 MB–2,7 GB, CPU tối đa 2 nhân, ngủ sau 12 giờ không truy cập. App từ repo GitHub riêng tư mặc định chỉ nhà phát triển xem; mời người xem qua email (*Share*). Mỗi tài khoản chỉ có **1 app riêng tư**.
  - **RAM đo trên máy local** (một tiến trình): torch + streamlit 232 MB → thêm PhoBERT 1.033 MB → thêm BERTopic + bi-encoder 1.745 MB → sau 200 review 1.761 MB (đỉnh 1.783 MB). Dưới mức 2,7 GB. Nếu trên máy chủ bị thiếu RAM: tắt chủ đề cho review mới (chưa làm, chỉ làm nếu cần).
  - **Cách làm:** mô hình và dữ liệu mẫu ở repo mô hình **riêng tư** `Rustle04/do-an-demo-assets` trên Hugging Face (15 file, 519 MB, commit `78bf015`): `models/phobert-absa/*`, `models/bertopic/*`, `data/external/label_config.json`, `data/app.db` (tạo **mới** chỉ có `tgdd_mau`: 3.522 review, 82 sản phẩm, 5.887 predictions). Tạo/cập nhật bằng `python deploy/upload_assets.py --repo Rustle04/do-an-demo-assets` (cần `HF_TOKEN` có quyền ghi trong `.env`; script dừng nếu repo công khai; kiểm tra mã băm sau khi tải lên).
  - `src/remote_assets.py`: khi `REMOTE_ASSETS=1`, tải file còn thiếu bằng `snapshot_download(local_dir=ROOT, allow_patterns=["models/*", "data/*"])` về **đúng đường dẫn như máy local**, nên `inference.py`, `db.py` và các trang không sửa gì. Không đặt biến thì không làm gì.
  - `app/common.py` (chỉ thêm, đặt trước khi đọc `label_config.json`): chép `REMOTE_ASSETS`, `HF_ASSET_REPO`, `HF_ASSET_REVISION`, `HF_TOKEN` từ `st.secrets` sang `os.environ` (dùng `st.secrets.load_if_toml_exists()`, máy local không có secrets nên bỏ qua, không báo lỗi); nếu thiếu file thì tải trong `st.spinner`. Thanh bên có thêm dòng "Bản demo trực tuyến: dữ liệu bạn tải lên chỉ lưu tạm…" khi `REMOTE_ASSETS=1`.
  - `app/requirements.txt`: thư viện cho Linux, cùng phiên bản với local; torch lấy bằng `--find-links https://download.pytorch.org/whl/cpu/torch/` + `torch==2.15.0+cpu`. Streamlit Cloud đọc file cạnh `app/Home.py` trước file ở gốc, nên `requirements.txt` gốc không đổi. Đã kiểm tra bằng `pip install --dry-run --platform manylinux… --python-version 3.12 --only-binary=:all:`: mọi gói đều có wheel Linux.
  - **Đã kiểm tra trên máy:** `tests/test_remote_assets.py --online` (13 ca, đạt): bản sao code không có `data/`, `models/` tải từ Hub trong khoảng 30 giây, mã băm khớp, 5 trang chạy bằng AppTest với mô hình tải về. Thêm một lần chạy server Streamlit thật chỉ có `.streamlit/secrets.toml` (không đặt biến môi trường), mở bằng Chrome headless: app tự tải đủ file (30 giây), log không lỗi; thư mục tạm có token đã xóa.
  - **Secrets trên Streamlit Cloud** dùng token **chỉ đọc** riêng (`streamlit-demo`), không dùng token ghi trong `.env`. Các bước deploy, mời người xem, cập nhật: `deploy/HUONG_DAN_DEPLOY.md`.
  - SQLite trên máy chủ không bền: dữ liệu tải lên mất khi app khởi động lại hoặc ngủ; dữ liệu mẫu luôn được tải lại.
  - **Đã deploy (9/12, người dùng bấm trên share.streamlit.io):** URL https://review-absa-data.streamlit.app/; repo `Render2004/do-an` (riêng tư), branch `main`, main file `app/Home.py`, Python 3.12. Secrets gồm 3 khóa `REMOTE_ASSETS = "1"`, `HF_ASSET_REPO = "Rustle04/do-an-demo-assets"`, `HF_TOKEN` (token Read riêng `streamlit-demo`; giá trị không ghi trong tài liệu). Chưa đặt `HF_ASSET_REVISION`.
  - **Kết quả kiểm tra trên máy chủ (9/12):** Kiểm tra từ ngoài: truy cập không đăng nhập bị chuyển hướng HTTP 303 sang `share.streamlit.io/-/auth/app` (chế độ riêng tư có hiệu lực). Người dùng đăng nhập và xác nhận **cả 4 mục đều ổn**: (1) Trang chủ hiện 3.522 review / 82 sản phẩm / 5.887 lượt nhắc, có dòng "Bản demo trực tuyến" ở thanh bên; (2) Phân tích nhanh, ví dụ đầu cho Camera – Chê, Pin – Khen, Giá – Khen (chưa chắc), giống máy local; (3) Dashboard, So sánh có biểu đồ; (4) log trong *Manage app* không có lỗi, không có "over its resource limits".
  - **Vận hành bản demo:** mời/bỏ người xem ở *Share* (mỗi tài khoản miễn phí chỉ 1 app riêng tư); *Manage app* → *Reboot app* để khởi động lại (tải lại tài nguyên); đổi mô hình hoặc dữ liệu mẫu thì chạy lại `deploy/upload_assets.py` rồi Reboot; thu hồi quyền tải mô hình bằng cách xóa token `streamlit-demo` trên Hugging Face. Mục `DEPLOY` trong `reports/results.md` có số liệu cho Chương 3/4.
- [x] **c) Nâng cấp Trang chủ** (`app/Home.py`). Nhánh `feat/home-page`. **Xong 9/12, đã merge vào `main`** (bản demo tự cập nhật; người dùng đã xem Trang chủ trên https://review-absa-data.streamlit.app/ ngày 10/12: mọi thứ ổn).
  - **Bố cục (từ trên xuống):** tiêu đề + một câu giới thiệu + 2 liên kết (Phân tích nhanh, Dashboard); 2 thẻ "Vấn đề" / "Hệ thống làm gì"; **ví dụ kết quả tĩnh** (câu "Máy chạy mượt, pin dùng được cả ngày nhưng camera chụp tối hơi mờ. Nhân viên tư vấn nhiệt tình." → Camera Chê 68%, Pin Khen 79%, Hiệu năng Khen 85%, Dịch vụ & phụ kiện Khen 88%; chủ đề "Trải nghiệm máy: mượt, camera"; vẽ bằng `aspect_cards_html()` có sẵn); "Cách dùng" 3 bước (xuất review → tải lên → xem kết quả) có liên kết; "Các chức năng" 4 thẻ (`st.grid`) có `st.page_link`; 3 chỉ số từ DB (giữ nguyên nhãn, `fmt_int`); mục mở rộng "Về mô hình" (phiên bản `model_version_light()`, Macro-F1 0,643 so với SVM 0,620, F1 phát hiện 0,908, F1 cảm xúc 0,816, BERTopic 10 chủ đề, 10 khía cạnh, hạn chế đã biết).
  - Người dùng chọn: giữ ví dụ tĩnh, **không** thêm "điểm nổi bật từ dữ liệu mẫu". Không đổi `common.py`, các trang khác, thư viện.
  - **Vì sao trang dùng `st.page_link` với thư mục `pages/`:** app đang dùng kiểu nhiều trang cũ (thư mục `app/pages/`), không dùng `st.navigation`. Đường dẫn trong `page_link` tính từ `app/Home.py` (ví dụ `"pages/1_Phan_tich_nhanh.py"`). Không chuyển sang `st.navigation` để khỏi đổi URL và cách chạy của các trang khác.
  - **Kiểm thử:** `tests/test_home_page.py` (15 ca, đạt): thay `ReviewAnalyzer.__init__` bằng hàm báo lỗi để chắc Trang chủ không nạp mô hình (đã thử: trang Phân tích nhanh thì bị bắt lỗi), 3 chỉ số khớp CSDL, ví dụ có thẻ Khen/Chê, 8 `page_link` trỏ tới trang có thật và đủ 4 trang, mục Về mô hình; MOCK: cảnh báo ở thanh bên, `switch_page` sang 4 trang không lỗi. Ghi 7 ca TC-01…TC-07 vào `reports/test_cases.md` (mục 2.8; tổng 62 ca). Chạy app thật (headless, agent API): 5 trang `ready`, log không cảnh báo. Không có số liệu mô hình mới nên không ghi `reports/results.md`.
- [x] **d) NMF bổ sung vào so sánh mô hình chủ đề.** Nhánh `feat/nmf`. **Xong 10/12, đã merge vào `main`.**
  - **Cách làm:** `src/topic_nmf.py` import `load_docs()`, `score_row()`, `KS`, `TOP_N`, `MIN_TOKENS`, `SEED` từ `topic_model.py` (import không chạy gì); **không** chạy lại `topic_model.py`. Số BERTopic/LDA đọc từ `reports/topic_k_grid.csv`. Script tự kiểm tra cách chấm: chấm lại từ khóa BERTopic K = 10 ra c_v 0,6241, khớp số đã lưu (lệch thì dừng). Cùng 8.823 review, cột `text_topic`, cùng Dictionary, top 10 từ, K = 5, 8, 10, 12, 15, 20, 25, 30.
  - **Cấu hình:** TF-IDF (tách theo dấu cách, `min_df=5`, `max_df=0.5` giống bộ lọc của LDA) → 8.823 × 1.591; `NMF(init="nndsvda", random_state=42, max_iter=1000)` (tất định). Frobenius cho cả dải K; KL (`solver="mu"`) ở K = 10. Chủ đề của review = argmax W; 18 review có W toàn 0 (mọi từ bị lọc) không gán chủ đề.
  - **Kết quả (mục `TOPIC_NMF` trong `reports/results.md`, dùng cho Chương 4):**

    | K = 10 | c_v | NPMI | Diversity |
    |---|---|---|---|
    | BERTopic | **0,624** | **0,083** | 0,812 |
    | LDA | 0,590 | 0,039 | 0,760 |
    | NMF (Frobenius) | 0,593 | 0,080 | 0,750 |
    | NMF (KL) | 0,606 | 0,066 | **0,900** |

  - **Cách đọc kết quả (dùng cho Chương 4):**
    - Ở cùng K = 10, BERTopic cao nhất ở c_v và NPMI. NMF (Frobenius) đứng thứ hai về c_v và NPMI; NPMI của NMF (0,080) gần BERTopic (0,083) và gấp đôi LDA (0,039). Nhưng diversity của NMF thấp nhất (0,750), vì các từ chung như "âm_thanh", "sài", "hàng", "về" lặp lại ở nhiều chủ đề.
    - NMF với KL divergence đổi lại diversity cao nhất (0,900) và c_v 0,606, nhưng NPMI giảm còn 0,066.
    - Giống LDA, NMF đạt c_v và NPMI cao nhất ở K = 5 (c_v 0,644, NPMI 0,103; c_v này cao hơn mọi mô hình ở mọi K trong dải quét), và cả ba độ đo giảm dần khi K tăng (diversity còn 0,600 ở K = 30). 5 chủ đề quá thô cho người bán, nên so sánh chính đặt ở K = 10.
    - Từ khóa NMF ở K = 10: tách rõ tai nghe, nhân viên/phục vụ, pin, sạc/cáp, bảo hành/đổi trả, và có riêng một chủ đề giá ("giá, tầm, rẻ, tiền"), trong khi BERTopic gộp giá vào "Đánh giá chung: chất lượng, giá". Điểm yếu: một chủ đề trộn lời khen chung với "cáp", "âm_thanh"; một chủ đề chỉ gồm từ chỉ thời gian sử dụng ("dùng, thấy, tháng, hiện_tại"); một chủ đề gộp khen máy ("đẹp, mượt") với lỗi máy ("nóng, lỗi, đơ"), trong khi BERTopic tách thành "Trải nghiệm máy" và "Lỗi máy"; không có chủ đề âm thanh riêng.
    - NMF huấn luyện dưới 2 giây mỗi K trên CPU và không cần mô hình embedding. Kết luận: BERTopic K = 10 vẫn là mô hình chính của hệ thống; NMF là đối chứng mạnh và rẻ.
  - **Hình:** `reports/figures/topic_coherence_k_3models.png`, 3 ô (c_v, NPMI, Diversity theo K), mỗi ô 3 đường: BERTopic xanh dương `#257de0` (marker tròn), LDA cam `#f47230` (vuông), NMF xanh ngọc `#00b894` (thoi). Đã chạy `validate_palette.py --pairs all` (nền sáng): đạt (CVD ΔE 12,6; thường 23,0); cam và xanh ngọc dưới 3:1 trên nền trắng nên mỗi đường có nhãn tên ở cuối, và số liệu có bảng trong `results.md`. Đã xem hình: nhãn không chồng nhau. Chỉ vẽ nền sáng (hình cho báo cáo in).
  - **Kiểm thử:** `tests/test_topic_nmf.py` (12 ca, đạt): cùng tập văn bản, cách chấm khớp, tất định, KL chạy được, file đầu ra khớp `results.md`, các mục DATA/TOPIC/ABSA_SVM/ABSA_PHOBERT không đổi so với `v1.0-core`, mô hình và file BERTopic/LDA không bị ghi đè. Thêm: mã băm 18 file được bảo vệ trước/sau khi chạy giống hệt. Không có ca mới trong `reports/test_cases.md` (không đổi ứng dụng).
- [ ] **e) Đăng nhập đơn giản. TẠM BỎ QUA (người dùng quyết định 19/12, để làm báo cáo); chưa có nhánh, chưa viết code.** Nhánh dự kiến `feat/login`. Ưu tiên thấp nhất, dễ ảnh hưởng mọi trang.
  - Kế hoạch đã nêu 19/12 (người dùng chưa duyệt, chọn bỏ qua): `src/db.py` thêm bảng `users` (username, salt, hash, created_at) và cột `reviews.owner` bằng `ALTER TABLE` có kiểm tra cột đã có; hàm `create_user`, `verify_user`, `list_sources(conn, owner)`; `save_reviews`, `delete_source`, `_where` nhận thêm `owner` để hai người trùng tên file không ghi đè/xóa của nhau. `app/common.py` thêm khối đăng nhập/đăng ký ở thanh bên (lưu người dùng trong `st.session_state`; không dùng `st.login` vì cần OIDC ngoài). Chưa đăng nhập: vẫn phân tích và tải kết quả về được, chỉ ẩn nút Lưu. Các trang Dashboard, So sánh, Tải dữ liệu đổi `db.stats(conn)["sources"]` thành `db.list_sources(conn, owner)`. `tests/test_pages.py` và `tests/test_upload_save.py` phải tạo người dùng thử rồi xóa. Hạn chế: F5 là mất đăng nhập; tài khoản trên bản demo mất khi app khởi động lại. Ước tính nửa ngày.
  - DB hiện chưa có chủ sở hữu: thêm bảng `users` và cột `owner` (mặc định NULL = dữ liệu chung) vào `reviews` theo kiểu chỉ thêm (mục 13.1). Dữ liệu mẫu `tgdd_mau` luôn dùng chung cho mọi người.
  - Mật khẩu băm (ví dụ `hashlib.scrypt` + salt), không lưu mật khẩu thô. Chưa đăng nhập thì vẫn dùng được Phân tích nhanh và dữ liệu mẫu, để không làm hỏng luồng demo hiện tại.
  - Kiểm thử lại toàn bộ `tests/` (các trang Tải dữ liệu, Dashboard, So sánh lọc theo người dùng).
