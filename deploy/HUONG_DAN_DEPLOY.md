# Triển khai bản demo lên Streamlit Community Cloud (cải tiến b)

Bản demo chạy cùng code với máy local. Khác biệt duy nhất: mô hình và dữ liệu mẫu không có trên GitHub, nên
lần khởi động đầu tiên ứng dụng tải chúng từ repo **riêng tư** trên Hugging Face Hub (`src/remote_assets.py`,
chỉ chạy khi đặt `REMOTE_ASSETS=1`).

**Bản demo đang chạy (deploy 9/12/2026):** https://review-absa-data.streamlit.app/ (riêng tư, chỉ người được mời xem được).

## Đã chuẩn bị sẵn

| Thứ | Ở đâu |
|---|---|
| Mô hình PhoBERT, BERTopic, `label_config.json`, CSDL mẫu (chỉ `tgdd_mau`) | Repo mô hình riêng tư `Rustle04/do-an-demo-assets` trên Hugging Face (tạo bằng `python deploy/upload_assets.py --repo Rustle04/do-an-demo-assets`) |
| Thư viện cho máy chủ Linux | `app/requirements.txt` (Streamlit Cloud đọc file này trước file ở thư mục gốc) |
| Embedding của BERTopic (`bkai-foundation-models/vietnamese-bi-encoder`) | Tự tải từ Hub (công khai) khi phân tích review đầu tiên |

## Các bước (làm trên trình duyệt)

1. **Tạo token chỉ đọc trên Hugging Face** (không dùng token ghi trong `.env`):
   https://huggingface.co/settings/tokens → *Create new token* → loại **Read** → đặt tên `streamlit-demo` → sao chép token.
2. Vào https://share.streamlit.io, đăng nhập bằng GitHub `Render2004`, cho phép Streamlit truy cập repo riêng tư `do-an`.
3. *Create app* → *Deploy a public app from GitHub* (vẫn chọn được repo riêng tư) và điền:
   - Repository: `Render2004/do-an`; Branch: `main`; Main file path: `app/Home.py`
   - App URL: tùy chọn (ví dụ `do-an-review-absa`).
4. Mở **Advanced settings**:
   - Python version: **3.12**
   - Secrets: dán đoạn sau, thay `hf_...` bằng token chỉ đọc ở bước 1:
     ```toml
     REMOTE_ASSETS = "1"
     HF_ASSET_REPO = "Rustle04/do-an-demo-assets"
     HF_TOKEN = "hf_..."
     ```
5. Bấm **Deploy**. Lần đầu cài thư viện mất khoảng 5–10 phút. Khi mở trang lần đầu, ứng dụng tải khoảng 520 MB
   từ Hugging Face (có dòng "Lần đầu khởi động máy chủ…"), sau đó mới hiện nội dung.
6. **Giới hạn người xem:** app từ repo riêng tư mặc định chỉ nhà phát triển xem được. Mời thầy, hội đồng ở
   *Share* (góc trên bên phải của app) → nhập email → *Invite*. Người được mời đăng nhập bằng Google (nếu email là
   Gmail) hoặc bằng link gửi qua email. Tài khoản miễn phí chỉ có **1 app riêng tư** cùng lúc.

## Kiểm tra sau khi deploy

- Trang chủ hiện 3 chỉ số (3.522 review, 82 sản phẩm…), thanh bên có dòng "Bản demo trực tuyến…".
- Phân tích nhanh: bấm một ví dụ rồi *Phân tích*. Lần đầu nạp PhoBERT và tải embedding BERTopic (khoảng 1 phút).
- Dashboard, So sánh hiển thị biểu đồ.
- Nếu lỗi: *Manage app* (góc dưới bên phải) → xem log, gửi lại phần log lỗi.

## Giới hạn của bản demo

- Tài nguyên máy chủ (Streamlit ghi "approximately", có thể đổi): RAM tối đa khoảng 2,7 GB, 2 nhân CPU. Ứng dụng
  dùng khoảng 1,8 GB khi đã nạp PhoBERT + BERTopic (đo trên máy local).
- Không có truy cập trong 12 giờ thì app ngủ; người xem bấm nút đánh thức, chờ vài phút (tải lại mô hình).
- SQLite trên máy chủ không bền: dữ liệu tải lên mất khi app khởi động lại hoặc ngủ. Dữ liệu mẫu luôn được tải lại.
- Chạy trên CPU dùng chung nên chậm hơn máy local.

## Cập nhật

- Sửa code rồi push lên `main`: Streamlit Cloud tự cập nhật.
- Đổi mô hình hoặc dữ liệu mẫu: chạy lại `python deploy/upload_assets.py --repo Rustle04/do-an-demo-assets`, rồi
  *Manage app* → *Reboot app* (máy chủ mới sẽ tải bản mới). Có thể cố định phiên bản bằng secret
  `HF_ASSET_REVISION = "<commit>"`.
- Thu hồi quyền truy cập mô hình: xóa token `streamlit-demo` trên Hugging Face.
