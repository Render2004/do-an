"""
download_visfd.py — Tải UIT-ViSFD từ Hugging Face và tạo file cấu hình nhãn ABSA.

Cách chạy:
    python src/download_visfd.py

Đầu ra (data/external/):
    visfd.csv           11.122 bình luận; cột split = train / dev / test (giữ nguyên cách chia gốc)
    label_config.json   10 khía cạnh × 4 lớp; dùng chung cho SVM, notebook PhoBERT và hệ thống

Nguồn: visolex/ViSFD (bản gốc github.com/LuongPhan/UIT-ViSFD).
Trích dẫn: Phan et al. (2021), SA2SL: From Aspect-Based Sentiment Analysis to Social Listening
System for Business Intelligence, KSEM 2021.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preprocess import PREPROCESS_VERSION  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "external"
HF_DATASET = "visolex/ViSFD"

# Thứ tự khía cạnh và lớp là CỐ ĐỊNH: đầu ra mô hình được hiểu theo đúng thứ tự này
ASPECTS = ["SCREEN", "CAMERA", "FEATURES", "BATTERY", "PERFORMANCE",
           "STORAGE", "DESIGN", "PRICE", "GENERAL", "SER&ACC"]
ASPECT_NAMES_VI = {
    "SCREEN": "Màn hình", "CAMERA": "Camera", "FEATURES": "Tính năng",
    "BATTERY": "Pin", "PERFORMANCE": "Hiệu năng", "STORAGE": "Bộ nhớ",
    "DESIGN": "Thiết kế", "PRICE": "Giá", "GENERAL": "Tổng thể",
    "SER&ACC": "Dịch vụ & phụ kiện",
}
CLASSES = ["none", "positive", "neutral", "negative"]
CLASS_NAMES_VI = ["Không nhắc đến", "Tích cực", "Trung tính", "Tiêu cực"]
RAW_SENTIMENT = {"Positive": 1, "Neutral": 2, "Negative": 3}
TAG_RE = re.compile(r"\{([^}]*)\}")


def main() -> None:
    from datasets import load_dataset
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")  # HF_TOKEN nếu có (chỉ để tránh giới hạn tốc độ, bộ dữ liệu là công khai)
    df = load_dataset(HF_DATASET)["train"].to_pandas()

    df = df.rename(columns={"type": "split"})[
        ["index", "split", "comment", "n_star", "date_time", "label"]]
    assert set(df["split"]) == {"train", "dev", "test"}, df["split"].unique()

    # Kiểm tra mọi nhãn đều thuộc bộ nhãn đã biết
    tags = Counter(t for lab in df["label"] for t in TAG_RE.findall(lab))
    known = {f"{a}#{s}" for a in ASPECTS for s in RAW_SENTIMENT} | {"OTHERS"}
    unknown = set(tags) - known
    assert not unknown, f"Nhãn lạ: {unknown}"

    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "visfd.csv", index=False, encoding="utf-8-sig")

    config = {
        "dataset": "UIT-ViSFD",
        "source": f"https://huggingface.co/datasets/{HF_DATASET}",
        "citation": "Phan et al. (2021), SA2SL, KSEM 2021",
        "aspects": ASPECTS,
        "aspect_names_vi": ASPECT_NAMES_VI,
        "classes": CLASSES,
        "class_names_vi": CLASS_NAMES_VI,
        "raw_sentiment_to_class": RAW_SENTIMENT,
        "ignored_tags": ["OTHERS"],
        "label_format": "{ASPECT#Sentiment};{ASPECT#Sentiment};...  ({OTHERS} = không thuộc khía cạnh nào)",
        "splits": df["split"].value_counts().to_dict(),
        "preprocess_version": PREPROCESS_VERSION,
    }
    (OUT / "label_config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2),
                                          encoding="utf-8")

    print(f"Đã lưu {len(df):,} bình luận: {config['splits']}")
    print(f"  {OUT / 'visfd.csv'}\n  {OUT / 'label_config.json'}")


if __name__ == "__main__":
    main()
