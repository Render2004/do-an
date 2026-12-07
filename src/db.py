"""
db.py — Cơ sở dữ liệu SQLite của hệ thống (data/app.db): tạo bảng, nạp dữ liệu mẫu, lưu và truy vấn.

Bảng (ERD, CLAUDE.md mục 6.4):
    products    id, name, brand, category                                   một dòng / sản phẩm
    reviews     id, product_id, content, stars, source, source_id,
                topic_id, topic_model, created_at                            một dòng / review
    predictions review_id, aspect, sentiment, label, confidence,
                model_version                                                một dòng / (review, khía cạnh được nhắc)

- Chủ đề nằm ở `reviews` vì mỗi review có đúng một chủ đề (-1 = không xác định), còn khía cạnh thì
  có thể nhiều. Review không nhắc khía cạnh nào thì không có dòng trong `predictions`.
- `label` theo quy ước label_config.json: 1 = tích cực, 2 = trung tính, 3 = tiêu cực
  (lớp 0 "không nhắc" không lưu). `sentiment` là tên lớp tương ứng.
- `source`: "tgdd_mau" cho dữ liệu mẫu đã crawl, tên file cho dữ liệu người dùng tải lên.

Dữ liệu mẫu: 3.522 review điện thoại trong data/processed/reviews_analysis.csv, khía cạnh từ
predictions_absa.csv (PhoBERT, Kaggle), chủ đề từ topics_bertopic.csv (BERTopic lúc huấn luyện).

Chạy:
    python src/db.py              # tạo data/app.db và nạp dữ liệu mẫu nếu chưa có
    python src/db.py --reset      # xóa và tạo lại
"""
import argparse
import json
import sqlite3
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "app.db"
PROCESSED = ROOT / "data" / "processed"
LABEL_CONFIG = ROOT / "data" / "external" / "label_config.json"
SAMPLE_SOURCE = "tgdd_mau"
SAMPLE_TOPIC_MODEL = "bertopic-k10"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL,
    brand     TEXT,
    category  TEXT,
    UNIQUE (name, brand, category)
);
CREATE TABLE IF NOT EXISTS reviews (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id  INTEGER REFERENCES products(id) ON DELETE CASCADE,
    content     TEXT NOT NULL,
    stars       INTEGER CHECK (stars BETWEEN 1 AND 5),
    source      TEXT NOT NULL,
    source_id   TEXT,
    topic_id    INTEGER NOT NULL DEFAULT -1,
    topic_model TEXT,
    created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS predictions (
    review_id     INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
    aspect        TEXT NOT NULL,
    sentiment     TEXT NOT NULL,
    label         INTEGER NOT NULL CHECK (label BETWEEN 1 AND 3),
    confidence    REAL,
    model_version TEXT NOT NULL,
    PRIMARY KEY (review_id, aspect)
);
CREATE INDEX IF NOT EXISTS idx_reviews_product ON reviews(product_id);
CREATE INDEX IF NOT EXISTS idx_reviews_source ON reviews(source);
CREATE INDEX IF NOT EXISTS idx_predictions_aspect ON predictions(aspect, label);
"""


def _label_config() -> dict:
    return json.loads(LABEL_CONFIG.read_text(encoding="utf-8"))


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    """Mở kết nối, bật khóa ngoại, tạo bảng nếu chưa có."""
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)   # Streamlit chạy nhiều luồng
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


# ----------------------------------------------------------------------
# Ghi dữ liệu
# ----------------------------------------------------------------------
def _product_ids(conn, products: pd.DataFrame) -> pd.Series:
    """products có cột name, brand, category → Series id (cùng index), tạo sản phẩm mới nếu chưa có."""
    keys = products[["name", "brand", "category"]].astype(object).where(products.notna(), None)
    # UNIQUE của SQLite không chặn trùng khi có NULL, nên tra trước bằng "IS", chưa có mới thêm
    ids = {}
    for key in keys.drop_duplicates().itertuples(index=False, name=None):
        row = conn.execute("SELECT id FROM products WHERE name = ? AND brand IS ? AND category IS ?",
                           key).fetchone()
        ids[key] = row[0] if row else conn.execute(
            "INSERT INTO products (name, brand, category) VALUES (?, ?, ?)", key).lastrowid
    return pd.Series([ids[k] for k in keys.itertuples(index=False, name=None)], index=products.index)


def save_reviews(conn, reviews: pd.DataFrame, preds: pd.DataFrame, source: str,
                 topic_model: str | None = None) -> int:
    """Lưu review cùng kết quả phân tích, trong một transaction. Trả về số review đã lưu.

    reviews: cột content (bắt buộc), product_name, brand, category, stars, source_id (tùy chọn).
    preds:   DataFrame từ ReviewAnalyzer.analyze_batch() hoặc predictions_absa.csv, cùng thứ tự
             với reviews: 10 cột khía cạnh (lớp 0–3), conf_<khía cạnh>, model_version, topic_id.
    """
    assert len(reviews) == len(preds)
    cfg = _label_config()
    reviews = reviews.reset_index(drop=True)
    preds = preds.reset_index(drop=True)
    now = datetime.now().isoformat(timespec="seconds")

    def col(name, default=None):
        return reviews[name] if name in reviews else pd.Series(default, index=reviews.index)

    with conn:   # commit khi xong, rollback nếu lỗi
        if reviews.get("product_name") is not None and reviews["product_name"].notna().any():
            prod = pd.DataFrame({"name": col("product_name").fillna("(không rõ sản phẩm)").astype(str),
                                 "brand": col("brand"), "category": col("category")})
            pid = _product_ids(conn, prod)
        else:
            pid = pd.Series(None, index=reviews.index, dtype=object)
        stars = pd.to_numeric(col("stars"), errors="coerce")
        stars = stars.where(stars.between(1, 5)).round()
        topics = preds["topic_id"] if "topic_id" in preds else pd.Series(-1, index=preds.index)
        source_ids = col("source_id")
        content = reviews["content"].fillna("").astype(str)

        review_ids = []
        for i in range(len(reviews)):
            cur = conn.execute(
                "INSERT INTO reviews (product_id, content, stars, source, source_id, topic_id, "
                "topic_model, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (None if pd.isna(pid[i]) else int(pid[i]), content[i],
                 None if pd.isna(stars[i]) else int(stars[i]), source,
                 None if pd.isna(source_ids[i]) else str(source_ids[i]),
                 int(topics[i]), topic_model, now))
            review_ids.append(cur.lastrowid)

        rows = []
        for j, aspect in enumerate(cfg["aspects"]):
            labels = preds[aspect].to_numpy()
            conf = preds[f"conf_{aspect}"].to_numpy() if f"conf_{aspect}" in preds else [None] * len(preds)
            for i in range(len(preds)):
                if labels[i]:
                    rows.append((review_ids[i], aspect, cfg["classes"][int(labels[i])], int(labels[i]),
                                 None if conf[i] is None else float(conf[i]),
                                 str(preds.at[i, "model_version"])))
        conn.executemany("INSERT INTO predictions VALUES (?, ?, ?, ?, ?, ?)", rows)
    return len(review_ids)


def delete_source(conn, source: str) -> int:
    """Xóa mọi review (và dự đoán) của một nguồn; xóa luôn sản phẩm không còn review."""
    with conn:
        n = conn.execute("DELETE FROM reviews WHERE source = ?", (source,)).rowcount
        conn.execute("DELETE FROM products WHERE id NOT IN (SELECT DISTINCT product_id FROM reviews "
                     "WHERE product_id IS NOT NULL)")
    return n


def load_sample(conn, force: bool = False) -> int:
    """Nạp 3.522 review điện thoại đã crawl làm dữ liệu mẫu. Bỏ qua nếu đã nạp (trừ khi force)."""
    if not force and conn.execute("SELECT 1 FROM reviews WHERE source = ? LIMIT 1",
                                  (SAMPLE_SOURCE,)).fetchone():
        return 0
    delete_source(conn, SAMPLE_SOURCE)
    rv = pd.read_csv(PROCESSED / "reviews_analysis.csv", encoding="utf-8-sig")
    rv = rv[rv["category"] == "dien_thoai"].reset_index(drop=True)
    pred = pd.read_csv(PROCESSED / "predictions_absa.csv", encoding="utf-8-sig").set_index("review_id")
    topics = pd.read_csv(PROCESSED / "topics_bertopic.csv", encoding="utf-8-sig").set_index("review_id")
    missing = set(rv["review_id"]) - set(pred.index)
    if missing:
        raise ValueError(f"{len(missing)} review điện thoại chưa có trong predictions_absa.csv")
    pred = pred.loc[rv["review_id"]].reset_index()
    pred["topic_id"] = topics["topic_id"].reindex(rv["review_id"]).fillna(-1).astype(int).to_numpy()
    reviews = pd.DataFrame({"content": rv["content"], "product_name": rv["product_name"],
                            "brand": rv["group"], "category": rv["category"], "stars": rv["stars"],
                            "source_id": rv["review_id"]})
    return save_reviews(conn, reviews, pred, SAMPLE_SOURCE, topic_model=SAMPLE_TOPIC_MODEL)


# ----------------------------------------------------------------------
# Truy vấn (cho Dashboard, So sánh)
# ----------------------------------------------------------------------
def _where(brands=None, product_ids=None, stars=None, sources=None) -> tuple[str, list]:
    cond, params = [], []
    for column, values in [("p.brand", brands), ("r.product_id", product_ids),
                           ("r.stars", stars), ("r.source", sources)]:
        if values:
            values = list(values)
            cond.append(f"{column} IN ({','.join('?' * len(values))})")
            params += values
    return ("WHERE " + " AND ".join(cond)) if cond else "", params


def get_reviews(conn, **filters) -> pd.DataFrame:
    """Review kèm sản phẩm, hãng, chủ đề. Lọc: brands, product_ids, stars, sources (danh sách)."""
    where, params = _where(**filters)
    return pd.read_sql_query(
        "SELECT r.id AS review_id, r.content, r.stars, r.source, r.source_id, r.topic_id, "
        "r.product_id, p.name AS product_name, p.brand, p.category "
        f"FROM reviews r LEFT JOIN products p ON p.id = r.product_id {where} ORDER BY r.id",
        conn, params=params)


def get_predictions(conn, **filters) -> pd.DataFrame:
    """Dạng dài: một dòng / (review, khía cạnh được nhắc), kèm sản phẩm, hãng, số sao."""
    where, params = _where(**filters)
    return pd.read_sql_query(
        "SELECT d.review_id, d.aspect, d.sentiment, d.label, d.confidence, d.model_version, "
        "r.stars, r.product_id, p.name AS product_name, p.brand "
        f"FROM predictions d JOIN reviews r ON r.id = d.review_id "
        f"LEFT JOIN products p ON p.id = r.product_id {where}",
        conn, params=params)


def aspect_summary(conn, **filters) -> pd.DataFrame:
    """Số lượt khen / trung tính / chê theo khía cạnh (đủ 10 khía cạnh, theo thứ tự label_config)."""
    cfg = _label_config()
    p = get_predictions(conn, **filters)
    t = (p.pivot_table(index="aspect", columns="sentiment", values="review_id", aggfunc="count")
         .reindex(index=cfg["aspects"], columns=cfg["classes"][1:]).fillna(0).astype(int))
    t["total"] = t.sum(axis=1)
    t.insert(0, "aspect_vi", [cfg["aspect_names_vi"][a] for a in t.index])
    return t.reset_index()


def get_products(conn, sources=None) -> pd.DataFrame:
    """Sản phẩm kèm số review, để làm bộ lọc."""
    where, params = _where(sources=sources)
    return pd.read_sql_query(
        "SELECT p.id, p.name, p.brand, p.category, COUNT(r.id) AS n_reviews "
        f"FROM products p JOIN reviews r ON r.product_id = p.id {where} "
        "GROUP BY p.id ORDER BY p.brand, p.name", conn, params=params)


def stats(conn) -> dict:
    q = lambda s: conn.execute(s).fetchone()[0]   # noqa: E731
    return {"products": q("SELECT COUNT(*) FROM products"), "reviews": q("SELECT COUNT(*) FROM reviews"),
            "predictions": q("SELECT COUNT(*) FROM predictions"),
            "sources": dict(conn.execute("SELECT source, COUNT(*) FROM reviews GROUP BY source").fetchall())}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true", help="xóa data/app.db và tạo lại")
    a = ap.parse_args()
    if a.reset and DB_PATH.exists():
        DB_PATH.unlink()
        print(f"Đã xóa {DB_PATH}")
    t = time.perf_counter()
    c = connect()
    n = load_sample(c)
    print(f"Nạp {n:,} review mẫu trong {time.perf_counter() - t:.1f} giây" if n else "Dữ liệu mẫu đã có, bỏ qua")
    print(stats(c))
    print(aspect_summary(c).to_string(index=False))
