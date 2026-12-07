"""Tạo file review mẫu để tải lên trang Tải dữ liệu khi demo / chụp ảnh màn hình.

Lấy 70 review mỗi sản phẩm của 3 điện thoại trong data/processed/reviews_analysis.csv, đặt tên cột giống
file người bán xuất từ trang quản lý shop. Không có thông tin người đánh giá.

Chạy từ thư mục gốc: python tests/make_demo_upload.py
Đầu ra: data/demo/review_shop_mau.xlsx và .csv (UTF-8 BOM, mở được bằng Excel)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "demo"
PRODUCTS = ["Samsung Galaxy S24 Ultra 5G 12GB/256GB", "Realme C55", "Xiaomi Redmi Note 14 Pro 5G 8GB/256GB"]
PER_PRODUCT = 70

rv = pd.read_csv(ROOT / "data" / "processed" / "reviews_analysis.csv", encoding="utf-8-sig")
rv = rv[rv["product_name"].isin(PRODUCTS)]
missing = set(PRODUCTS) - set(rv["product_name"])
assert not missing, f"Không thấy sản phẩm: {missing}"
pick = (rv.groupby("product_name").sample(n=PER_PRODUCT, random_state=42)
        .sample(frac=1, random_state=42).reset_index(drop=True))
out = pd.DataFrame({"STT": range(1, len(pick) + 1), "Tên sản phẩm": pick["product_name"], "Hãng": pick["group"],
                    "Số sao": pick["stars"].astype(int), "Nội dung đánh giá": pick["content"]})
OUT.mkdir(parents=True, exist_ok=True)
out.to_excel(OUT / "review_shop_mau.xlsx", index=False)
out.to_csv(OUT / "review_shop_mau.csv", index=False, encoding="utf-8-sig")
print(f"Đã tạo {len(out)} review:", out["Tên sản phẩm"].value_counts().to_dict())
print(f"→ {OUT / 'review_shop_mau.xlsx'}")
