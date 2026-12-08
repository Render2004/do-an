"""
remote_assets.py — Tải mô hình và dữ liệu mẫu từ Hugging Face Hub khi chạy trên máy chủ
(Streamlit Community Cloud), vì data/ và models/ không có trên GitHub.

Chỉ chạy khi biến môi trường REMOTE_ASSETS=1. Trên máy local (không đặt biến) không làm gì cả,
ứng dụng đọc mô hình ở models/ như cũ.

File được tải về đúng vị trí như trên máy local (cùng đường dẫn tương đối), nên inference.py, db.py
và các trang không phải sửa gì:
    models/phobert-absa/*            PhoBERT ABSA (khoảng 540 MB)
    models/bertopic/*                BERTopic K = 10 (embedding vẫn tự tải từ Hub khi nạp lần đầu)
    data/external/label_config.json
    data/app.db                      CSDL chỉ có dữ liệu mẫu tgdd_mau (tạo bằng deploy/upload_assets.py)

Biến môi trường (trên Streamlit Cloud đặt trong mục Secrets, app/common.py chép sang os.environ):
    REMOTE_ASSETS=1
    HF_ASSET_REPO=<tài khoản>/<repo>     repo mô hình riêng tư chứa các file trên
    HF_TOKEN=<token chỉ đọc>
    HF_ASSET_REVISION=<commit>           tùy chọn: cố định phiên bản tài nguyên
"""
import os
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Các file bắt buộc phải có sau khi tải (kiểm tra theo đường dẫn tương đối với ROOT)
REQUIRED = [
    "models/phobert-absa/model.safetensors",
    "models/phobert-absa/config.json",
    "models/phobert-absa/label_config.json",
    "models/phobert-absa/vocab.txt",
    "models/phobert-absa/bpe.codes",
    "models/bertopic/meta.json",
    "data/external/label_config.json",
    "data/app.db",
]
ALLOW_PATTERNS = ["models/*", "data/*"]
_LOCK = threading.Lock()


def enabled() -> bool:
    return os.environ.get("REMOTE_ASSETS") == "1"


def missing(root: Path = ROOT) -> list[str]:
    return [p for p in REQUIRED if not (root / p).exists()]


def ensure_assets(root: Path = ROOT) -> list[str]:
    """Tải các file còn thiếu từ HF_ASSET_REPO. Trả về danh sách file đã thiếu (rỗng nếu không phải tải).
    Không làm gì khi REMOTE_ASSETS khác "1"."""
    if not enabled():
        return []
    need = missing(root)
    if not need:
        return []
    with _LOCK:                       # nhiều phiên mở cùng lúc: chỉ một phiên tải
        need = missing(root)
        if not need:
            return []
        repo = os.environ.get("HF_ASSET_REPO")
        if not repo:
            raise RuntimeError("REMOTE_ASSETS=1 nhưng chưa đặt HF_ASSET_REPO")
        from huggingface_hub import snapshot_download
        snapshot_download(repo_id=repo, repo_type="model",
                          revision=os.environ.get("HF_ASSET_REVISION") or None,
                          token=os.environ.get("HF_TOKEN") or None,
                          local_dir=root, allow_patterns=ALLOW_PATTERNS)
        still = missing(root)
        if still:
            raise RuntimeError(f"Repo {repo} thiếu file: {still}")
        return need
