"""
upload_utils.py — Đọc file người dùng tải lên và đoán cột (tách khỏi trang để kiểm thử được).

    df = read_uploaded("reviews.csv", data_bytes)     # ValueError kèm thông báo tiếng Việt nếu lỗi
    guess = guess_columns(df)                         # {"content": ..., "product": ..., "brand": ..., "stars": ...}
"""
import csv
import io
import unicodedata
from pathlib import Path

import pandas as pd

MAX_ROWS = 5000
ALLOWED_EXT = (".csv", ".txt", ".xlsx")

# Tên cột hay gặp (so sánh sau khi bỏ dấu, chữ thường, bỏ khoảng trắng / gạch dưới)
COLUMN_HINTS = {
    "content": ["noidung", "content", "review", "comment", "danhgia", "binhluan", "nhanxet", "text",
                "noidungdanhgia", "phanhoi"],
    "product": ["sanpham", "tensanpham", "product", "productname", "ten", "model", "mathang"],
    "brand": ["hang", "brand", "thuonghieu", "nhasanxuat", "group"],
    "stars": ["sao", "sosao", "star", "stars", "rating", "diem", "danhgiasao"],
}


def _norm(name: str) -> str:
    s = unicodedata.normalize("NFD", str(name).lower().replace("đ", "d"))
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return "".join(ch for ch in s if ch.isalnum())


def _read_csv(data: bytes) -> pd.DataFrame:
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        encodings = ["utf-16"]
    elif b"\x00" in data[:4096]:
        raise ValueError("File không phải dạng văn bản CSV (có thể là file nhị phân bị đổi đuôi).")
    else:
        encodings = ["utf-8-sig", "cp1258"]          # cp1258: CSV lưu từ Excel tiếng Việt cũ
    for enc in encodings:
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("Không nhận ra bảng mã ký tự. Hãy lưu file dạng CSV UTF-8.")
    text = unicodedata.normalize("NFC", text)        # cp1258 lưu dấu thanh tách rời
    if not text.strip():
        raise ValueError("File trống, không có dữ liệu.")
    try:
        sep = csv.Sniffer().sniff(text[:20000], delimiters=",;\t|").delimiter
    except csv.Error:
        sep = ","
    try:
        return pd.read_csv(io.StringIO(text), sep=sep, dtype=object, skip_blank_lines=True)
    except pd.errors.EmptyDataError:
        raise ValueError("File trống, không có dữ liệu.")
    except Exception as e:  # noqa: BLE001
        raise ValueError(f"Không đọc được file CSV ({type(e).__name__}): kiểm tra lại định dạng.")


def read_uploaded(name: str, data: bytes) -> pd.DataFrame:
    """Đọc CSV/Excel thành DataFrame (mọi cột dạng chuỗi). Lỗi → ValueError có thông báo tiếng Việt."""
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXT:
        raise ValueError(f"Định dạng {ext or '(không có đuôi)'} chưa được hỗ trợ. Hãy dùng file .csv hoặc .xlsx.")
    if not data:
        raise ValueError("File trống (0 byte).")
    if ext == ".xlsx":
        try:
            df = pd.read_excel(io.BytesIO(data), dtype=object)      # trang tính đầu tiên
        except Exception as e:  # noqa: BLE001
            raise ValueError(f"Không đọc được file Excel ({type(e).__name__}). File có thể bị hỏng "
                             "hoặc không phải .xlsx thật.")
    else:
        df = _read_csv(data)
    df = df.dropna(how="all").dropna(axis=1, how="all")
    df.columns = [str(c).strip() for c in df.columns]
    if df.empty or len(df.columns) == 0:
        raise ValueError("File không có dòng dữ liệu nào (chỉ có tiêu đề hoặc toàn ô trống).")
    return df.reset_index(drop=True)


def guess_columns(df: pd.DataFrame) -> dict:
    """Đoán cột nội dung, sản phẩm, hãng, số sao theo tên cột; cột nội dung mặc định là cột chữ dài nhất."""
    norm = {c: _norm(c) for c in df.columns}
    out = {}
    for role, hints in COLUMN_HINTS.items():
        exact = [c for c in df.columns if norm[c] in hints]
        partial = [c for c in df.columns if any(h in norm[c] for h in hints if len(h) >= 5)]
        out[role] = (exact or partial or [None])[0]
    if out["content"] is None:
        lengths = {c: df[c].dropna().astype(str).str.len().mean() for c in df.columns}
        out["content"] = max(lengths, key=lambda c: lengths[c] or 0)
    used = {out["content"]}
    for role in ("product", "brand", "stars"):        # một cột chỉ gán cho một vai trò
        if out[role] in used:
            out[role] = None
        used.add(out[role])
    return out


def parse_stars(s: pd.Series) -> pd.Series:
    """'5', '4.0', '3 sao', '★★★' → số 1–5; giá trị khác → NaN."""
    def one(v):
        if pd.isna(v):
            return None
        t = str(v).strip()
        if t and set(t) <= {"★", "☆"}:
            return t.count("★")
        num = pd.to_numeric(t.split()[0].replace(",", "."), errors="coerce") if t else None
        return num if num is not None and not pd.isna(num) and 1 <= num <= 5 else None
    return pd.to_numeric(s.map(one), errors="coerce").round()


TEMPLATE = pd.DataFrame({
    "noi_dung": ["Pin trâu, chụp ảnh đẹp nhưng giá hơi cao", "Giao hàng chậm, nhân viên không nhiệt tình",
                 "Máy chạy mượt, màn hình sáng rõ"],
    "san_pham": ["Điện thoại A", "Điện thoại A", "Điện thoại B"],
    "hang": ["Hãng X", "Hãng X", "Hãng Y"],
    "so_sao": [4, 2, 5],
})
