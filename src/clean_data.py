"""
clean_data.py — Làm sạch dữ liệu review crawl từ Thế Giới Di Động (Tuần 1 - Ngày 6).

Cách chạy:
    python src/clean_data.py --input "data/raw" --output "data/processed"

Đầu vào (trong thư mục --input):
    tgdd_reviews_combined_new.csv   (điện thoại)
    tgdd_laptop_reviews_raw.csv     (laptop)
    tgdd_phukien_reviews_raw.csv    (phụ kiện)

Đầu ra (trong thư mục --output):
    reviews_clean.csv       toàn bộ review sau khi làm sạch (giữ cả review ngắn, có cột is_short)
    reviews_analysis.csv    review dùng cho mô hình (bỏ review < MIN_WORDS từ)
    cleaning_log.csv        số dòng bị loại ở từng bước
"""
import argparse
import re
import unicodedata
from pathlib import Path

import pandas as pd

LONG_WORDS = 8  # review từ 8 từ trở lên mà trùng nội dung thì chắc chắn là cùng một review
MIN_WORDS = 3  # review ngắn hơn ngưỡng này không đủ thông tin cho ABSA / mô hình chủ đề

FILES = {
    "dien_thoai": "tgdd_reviews_combined_new.csv",
    "laptop": "tgdd_laptop_reviews_raw.csv",
    "phu_kien": "tgdd_phukien_reviews_raw.csv",
}

# Chữ của giao diện web bị crawler lấy nhầm thành nội dung review
UI_NOISE_PATTERNS = [
    r"^Hữu ích(\s*\(\d+\))?\s*Đã dùng khoảng\s+\d+\s*(ngày|tuần|tháng|năm)$",
    r"^Sẽ giới thiệu cho bạn bè, người thân$",
]
UI_NOISE_RE = re.compile("|".join(UI_NOISE_PATTERNS), flags=re.IGNORECASE)

PHONE_BRANDS = {
    "iphone": "Apple", "samsung": "Samsung", "xiaomi": "Xiaomi", "oppo": "OPPO",
    "vivo": "vivo", "realme": "realme", "honor": "HONOR", "nokia": "Nokia",
    "masstel": "Masstel", "mobell": "Mobell", "tecno": "Tecno",
}
LAPTOP_BRANDS = {
    "asus": "Asus", "acer": "Acer", "hp": "HP", "lenovo": "Lenovo",
    "msi": "MSI", "dell": "Dell", "gigabyte": "Gigabyte",
}
ACCESSORY_TYPES = {
    "cap": "Cáp sạc", "tai": "Tai nghe", "pin": "Pin dự phòng", "op": "Ốp lưng",
    "sac": "Củ sạc", "usb": "USB", "ep": "Ép lưng/Dán", "bao": "Bao da",
}


def normalize_text(s: str) -> str:
    """Chuẩn hóa Unicode về NFC, gộp xuống dòng và khoảng trắng thừa."""
    s = unicodedata.normalize("NFC", str(s))
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def normalize_product(name: str) -> str:
    """Tên sản phẩm: chuẩn hóa khoảng trắng, đưa 'Iphone' về 'iPhone' cho thống nhất."""
    name = normalize_text(name)
    name = re.sub(r"^iphone", "iPhone", name, flags=re.IGNORECASE)
    return name


def get_group(category: str, product: str) -> str:
    """Hãng (điện thoại, laptop) hoặc loại phụ kiện."""
    first = product.split()[0].lower() if product else ""
    table = {"dien_thoai": PHONE_BRANDS, "laptop": LAPTOP_BRANDS,
             "phu_kien": ACCESSORY_TYPES}[category]
    return table.get(first, "Khác")


def main(input_dir: Path, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    log = []

    frames = []
    for cat, fname in FILES.items():
        df = pd.read_csv(input_dir / fname)
        df["category"] = cat
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    log.append(("0. Dữ liệu thô", len(df)))

    # 1. Chuẩn hóa văn bản
    df["content"] = df["content"].astype(str).map(normalize_text)
    df["product_name"] = df["product_name"].astype(str).map(normalize_product)

    # 2. Bỏ dòng rỗng
    df = df[df["content"].str.len() > 0]
    log.append(("1. Bỏ review rỗng", len(df)))

    # 3. Bỏ chữ giao diện bị crawl nhầm
    df = df[~df["content"].str.match(UI_NOISE_RE)]
    log.append(("2. Bỏ chữ giao diện crawl nhầm", len(df)))

    # 4. Bỏ trùng.
    #    File điện thoại gộp 2 lần crawl, cùng một máy có 2 cách đặt tên
    #    ("iPhone 15 Plus" và "iPhone 15 Plus 128GB") nên cùng review xuất hiện 2 lần.
    #    - Review dài (>= LONG_WORDS từ): trùng nội dung + số sao trong cùng ngành hàng là trùng.
    #    - Review ngắn ("Tốt", "Ok"...): chỉ coi là trùng khi cùng sản phẩm, vì nhiều người viết giống nhau.
    key = df["content"].str.lower()
    is_long = df["content"].str.split().str.len() >= LONG_WORDS
    scope = df["category"].where(is_long, df["category"] + "|" + df["product_name"])
    df = df[~pd.DataFrame({"scope": scope, "s": df["stars"], "c": key}).duplicated()]
    log.append(("3. Bỏ review trùng lặp", len(df)))

    # 5. Thêm cột phục vụ phân tích
    df["group"] = [get_group(c, p) for c, p in zip(df["category"], df["product_name"])]
    df["n_words"] = df["content"].str.split().str.len()
    df["is_short"] = df["n_words"] < MIN_WORDS
    df = df.reset_index(drop=True)
    df.insert(0, "review_id", [f"tgdd_{i:06d}" for i in range(len(df))])

    cols = ["review_id", "category", "group", "product_name", "stars",
            "content", "n_words", "is_short", "scraped_at"]
    df = df[cols]
    df.to_csv(output_dir / "reviews_clean.csv", index=False, encoding="utf-8-sig")

    analysis = df[~df["is_short"]]
    log.append((f"4. Bỏ review dưới {MIN_WORDS} từ (tập phân tích)", len(analysis)))
    analysis.to_csv(output_dir / "reviews_analysis.csv", index=False, encoding="utf-8-sig")

    pd.DataFrame(log, columns=["buoc", "so_dong_con_lai"]).to_csv(
        output_dir / "cleaning_log.csv", index=False, encoding="utf-8-sig")
    for step, n in log:
        print(f"{step:<45} {n:>7,}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=Path("data/raw"))
    ap.add_argument("--output", type=Path, default=Path("data/processed"))
    a = ap.parse_args()
    main(a.input, a.output)
