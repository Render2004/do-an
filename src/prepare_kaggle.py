"""
prepare_kaggle.py — Chuẩn bị thư mục kaggle_upload/ để fine-tune PhoBERT trên Kaggle.

Tách từ sẵn trên máy bằng preprocess() của src/preprocess.py (cùng hàm hệ thống dùng lúc dự đoán),
nên notebook Kaggle không cần cài underthesea và không thể lệch tiền xử lý.

Đầu ra (kaggle_upload/):
    visfd_seg.csv          UIT-ViSFD 11.122 câu, giữ nguyên cột split (train/dev/test) và nhãn gốc,
                           thêm cột text_seg = preprocess(comment)
    phone_reviews_seg.csv  3.522 review điện thoại TGDĐ (category = dien_thoai), thêm text_seg
    label_config.json      thứ tự 10 khía cạnh, 4 lớp (copy, kèm preprocess_version hiện tại)
    evaluate.py            hàm đánh giá dùng chung với SVM
    preprocess.py          bản lưu kèm để đối chiếu (notebook không chạy file này)
    manifest.json          số dòng, phiên bản tiền xử lý, thời điểm tạo

Chạy:
    python src/prepare_kaggle.py
"""
import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from preprocess import PREPROCESS_VERSION, preprocess  # noqa: E402

EXTERNAL = ROOT / "data" / "external"
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "kaggle_upload"


def segment_column(texts: pd.Series, name: str) -> pd.Series:
    """Tách từ cả cột, in tiến độ mỗi 2.000 dòng."""
    start = time.perf_counter()
    out = []
    for i, t in enumerate(texts, 1):
        out.append(preprocess(t))
        if i % 2000 == 0 or i == len(texts):
            print(f"  {name}: {i:,}/{len(texts):,} ({time.perf_counter() - start:.0f} giây)")
    return pd.Series(out, index=texts.index)


def main():
    OUT.mkdir(exist_ok=True)
    cfg = json.loads((EXTERNAL / "label_config.json").read_text(encoding="utf-8"))
    t0 = time.perf_counter()

    # 1. UIT-ViSFD: giữ nguyên cách chia gốc
    print("[1/3] Tách từ UIT-ViSFD")
    visfd = pd.read_csv(EXTERNAL / "visfd.csv", encoding="utf-8-sig")
    counts = visfd["split"].value_counts().to_dict()
    assert counts == cfg["splits"], f"Số câu train/dev/test lệch label_config.json: {counts}"
    visfd["text_seg"] = segment_column(visfd["comment"], "ViSFD")
    visfd = visfd[["index", "split", "comment", "label", "text_seg"]]
    visfd.to_csv(OUT / "visfd_seg.csv", index=False, encoding="utf-8-sig")
    n_empty_visfd = int((visfd["text_seg"].str.len() == 0).sum())
    print(f"  Đã lưu visfd_seg.csv: {len(visfd):,} câu {counts}, rỗng sau tiền xử lý: {n_empty_visfd}")

    # 2. Review điện thoại đã crawl
    print("[2/3] Tách từ review điện thoại TGDĐ")
    rv = pd.read_csv(PROCESSED / "reviews_analysis.csv", encoding="utf-8-sig")
    phone = rv[rv["category"] == "dien_thoai"].copy()
    phone["text_seg"] = segment_column(phone["content"], "Điện thoại")
    phone = phone[["review_id", "group", "product_name", "stars", "content", "text_seg"]]
    phone.to_csv(OUT / "phone_reviews_seg.csv", index=False, encoding="utf-8-sig")
    n_empty_phone = int((phone["text_seg"].str.len() == 0).sum())
    print(f"  Đã lưu phone_reviews_seg.csv: {len(phone):,} review, rỗng: {n_empty_phone}")

    # 3. File code và cấu hình đi kèm
    print("[3/3] Chép evaluate.py, preprocess.py, label_config.json")
    shutil.copy2(ROOT / "src" / "evaluate.py", OUT / "evaluate.py")
    shutil.copy2(ROOT / "src" / "preprocess.py", OUT / "preprocess.py")
    cfg["preprocess_version"] = PREPROCESS_VERSION
    (OUT / "label_config.json").write_text(
        json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    manifest = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "preprocess_version": PREPROCESS_VERSION,
        "preprocess_function": "preprocess (chuẩn hóa + tách từ underthesea, giữ dấu câu)",
        "visfd_rows": len(visfd), "visfd_splits": counts, "visfd_empty_text_seg": n_empty_visfd,
        "phone_rows": len(phone), "phone_empty_text_seg": n_empty_phone,
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\nXong trong {time.perf_counter() - t0:.0f} giây. Các file trong {OUT}:")
    for f in sorted(OUT.iterdir()):
        print(f"  {f.name:24s} {f.stat().st_size / 1024:8.0f} KB")


if __name__ == "__main__":
    main()
