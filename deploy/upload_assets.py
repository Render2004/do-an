"""
upload_assets.py — Đưa mô hình và dữ liệu mẫu lên một repo mô hình RIÊNG TƯ trên Hugging Face Hub, để bản
triển khai trên Streamlit Community Cloud tải về (src/remote_assets.py). Chạy trên máy local.

    python deploy/upload_assets.py --repo <tài khoản>/<repo>            # tạo repo riêng tư (nếu chưa có) và tải lên
    python deploy/upload_assets.py --repo <tài khoản>/<repo> --dry-run  # chỉ in danh sách file

Cần HF_TOKEN có quyền ghi trong .env. Tải lên (giữ nguyên đường dẫn tương đối như trong dự án):
    models/phobert-absa/*, models/bertopic/*, data/external/label_config.json,
    data/app.db  — tạo MỚI từ dữ liệu mẫu (chỉ có tgdd_mau), không lấy data/app.db đang dùng trên máy.
Không đưa lên: dữ liệu thô, các file CSV đã xử lý, dữ liệu người bán tải lên.
"""
import argparse
import hashlib
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dotenv import dotenv_values  # noqa: E402

import db  # noqa: E402
from remote_assets import REQUIRED  # noqa: E402

FOLDERS = ["models/phobert-absa", "models/bertopic"]
FILES = ["data/external/label_config.json"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def build_sample_db(path: Path) -> dict:
    """CSDL mới chỉ có dữ liệu mẫu tgdd_mau."""
    conn = db.connect(path)
    db.load_sample(conn)
    info = db.stats(conn)
    conn.close()
    return info


def collect(tmp: Path) -> list[tuple[Path, str]]:
    """(file trên máy, đường dẫn trong repo)."""
    items = []
    for folder in FOLDERS:
        for p in sorted((ROOT / folder).rglob("*")):
            if p.is_file():
                items.append((p, p.relative_to(ROOT).as_posix()))
    items += [(ROOT / f, f) for f in FILES]
    sample_db = tmp / "app.db"
    info = build_sample_db(sample_db)
    print(f"CSDL mẫu mới: {info}")
    items.append((sample_db, "data/app.db"))
    return items


README = """---
license: other
---
# Tài nguyên cho bản demo trực tuyến (riêng tư)

Mô hình PhoBERT ABSA (fine-tune trên UIT-ViSFD), BERTopic K = 10 và CSDL dữ liệu mẫu của đồ án
"Phân tích chủ đề và cảm xúc theo khía cạnh từ đánh giá sản phẩm tiếng Việt".
Dùng cho mục đích học tập; không phát tán lại. Tạo bằng `deploy/upload_assets.py`.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="<tài khoản>/<repo>, ví dụ Rustle04/do-an-demo-assets")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        items = collect(Path(tmp))
        paths = {p for _, p in items}
        missing = [r for r in REQUIRED if r not in paths]
        if missing:
            sys.exit(f"Thiếu file bắt buộc: {missing}")
        total = sum(f.stat().st_size for f, _ in items)
        for f, p in items:
            print(f"  {p:55s} {f.stat().st_size / 2**20:9.2f} MB")
        print(f"Tổng: {len(items)} file, {total / 2**20:.0f} MB")
        if a.dry_run:
            return

        token = dotenv_values(ROOT / ".env").get("HF_TOKEN")
        if not token:
            sys.exit("Thiếu HF_TOKEN trong .env")
        from huggingface_hub import CommitOperationAdd, HfApi
        api = HfApi(token=token)
        api.create_repo(a.repo, repo_type="model", private=True, exist_ok=True)
        if not api.repo_info(a.repo, repo_type="model").private:
            sys.exit(f"Repo {a.repo} đang CÔNG KHAI — dừng, không tải lên.")
        ops = [CommitOperationAdd(path_in_repo=p, path_or_fileobj=str(f)) for f, p in items]
        ops.append(CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=README.encode("utf-8")))
        commit = api.create_commit(a.repo, repo_type="model", operations=ops,
                                   commit_message="Tài nguyên cho bản demo Streamlit Cloud")
        print(f"Đã tải lên {a.repo} (riêng tư). Commit: {commit.oid}")
        print(f"Đặt HF_ASSET_REVISION = \"{commit.oid}\" trong Secrets để cố định phiên bản.")
        # Kiểm tra lại mã băm của file lớn nhất
        big = max(items, key=lambda x: x[0].stat().st_size)
        remote = api.get_paths_info(a.repo, [big[1]], repo_type="model", expand=True)[0]
        ok = remote.lfs is not None and remote.lfs.sha256 == sha256(big[0])
        print(f"Kiểm tra mã băm {big[1]}: {'khớp' if ok else 'KHÔNG KHỚP'}")


if __name__ == "__main__":
    main()
