"""
common.py — Phần dùng chung cho các trang Streamlit: nạp mô hình và CSDL một lần, cấu hình trang,
màu cảm xúc, thẻ khía cạnh, kiểu biểu đồ.

Mỗi trang trong app/pages/ đặt ở đầu file:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common import ...

Màu cảm xúc: thang phân kỳ xanh dương (khen) ↔ đỏ (chê), xám ở giữa (trung tính). Không dùng xanh lá ↔ đỏ
vì người mù màu đỏ-lục khó phân biệt. Đã kiểm tra (OKLab ΔE×100, mô phỏng Machado): nền sáng cặp kề
nhau ≥ 12,0 khi mô phỏng mù màu, ≥ 21 với mắt thường; nền tối ≥ 14,3 / ≥ 25. Hai màu xám có độ tương
phản dưới 3:1 so với nền, nên mọi biểu đồ đều kèm nhãn số, tooltip và bảng số liệu.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import remote_assets  # noqa: E402

# Bản triển khai trên máy chủ (Streamlit Community Cloud): biến lấy từ mục Secrets. Máy local không có
# secrets và không đặt REMOTE_ASSETS, nên đoạn dưới không làm gì.
SECRET_KEYS = ("REMOTE_ASSETS", "HF_ASSET_REPO", "HF_ASSET_REVISION", "HF_TOKEN")
try:
    if st.secrets.load_if_toml_exists():          # False (không báo lỗi) khi không có file secrets
        for _k in SECRET_KEYS:
            if _k in st.secrets and _k not in os.environ:
                os.environ[_k] = str(st.secrets[_k])
except Exception:
    pass
if remote_assets.enabled() and remote_assets.missing():
    with st.spinner("Lần đầu khởi động máy chủ: đang tải mô hình và dữ liệu mẫu (khoảng 600 MB, 1–3 phút)…"):
        remote_assets.ensure_assets()

import db  # noqa: E402
from inference import NO_ASPECT_TEXT, NO_TOPIC_NAME, ReviewAnalyzer  # noqa: E402

APP_NAME = "Phân tích đánh giá sản phẩm"
SAMPLE_LABEL = "Dữ liệu mẫu (Thế Giới Di Động)"
LABEL_CONFIG = json.loads((ROOT / "data" / "external" / "label_config.json").read_text(encoding="utf-8"))
ASPECTS = LABEL_CONFIG["aspects"]
ASPECT_VI = LABEL_CONFIG["aspect_names_vi"]

# Màu biểu đồ theo chế độ sáng / tối (bước tối chọn riêng, không tự đảo).
# series_a / series_b: hai màu phân loại cho trang So sánh (tím, cam). Không dùng xanh dương / đỏ để khỏi
# lẫn với khen / chê. Đã chạy validate_palette (skill dataviz): nền sáng ΔE mù màu 32,0, mắt thường 37,4;
# nền tối (#0e1117) 27,2 / 27,6. Cam trên nền sáng chỉ 2,88:1 nên biểu đồ có nhãn số và bảng số liệu.
CHART_COLORS = {
    "light": {"positive": "#257de0", "neutral": "#a3a3a3", "negative": "#ec4647", "accent": "#257de0",
              "series_a": "#6a4ce2", "series_b": "#f47230",
              "surface": "#ffffff", "text": "#191919", "text2": "#666666", "grid": "#e7e7e7", "axis": "#c2c2c2"},
    "dark": {"positive": "#338ced", "neutral": "#555555", "negative": "#eb6263", "accent": "#338ced",
             "series_a": "#9887ef", "series_b": "#e76624",
             "surface": "#0e1117", "text": "#efefef", "text2": "#9c9c9c", "grid": "#303030", "axis": "#474747"},
}
SENTIMENT_LABEL = {"positive": "Khen", "neutral": "Trung tính", "negative": "Chê"}

# Thẻ khía cạnh (Phân tích nhanh): (màu chữ, màu nền) — chữ luôn ghi rõ Khen/Chê, không chỉ dựa vào màu
CARD_STYLE = {
    "positive": ("#1b5fb4", "#e4effc"),
    "negative": ("#a52a1f", "#fbe6e4"),
    "neutral": ("#4d5156", "#eceef0"),
}


def page_setup(title: str) -> None:
    """Gọi đầu tiên ở mỗi trang."""
    st.set_page_config(page_title=f"{title} · {APP_NAME}", layout="wide")


@st.cache_resource(show_spinner="Đang nạp mô hình PhoBERT và BERTopic (chỉ lần đầu, khoảng 10 giây)…")
def get_analyzer() -> ReviewAnalyzer:
    return ReviewAnalyzer().warmup()


@st.cache_resource(show_spinner="Đang mở cơ sở dữ liệu…")
def get_db():
    conn = db.connect()
    db.load_sample(conn)          # lần đầu: nạp 3.522 review điện thoại mẫu
    return conn


def is_mock() -> bool:
    return os.environ.get("ABSA_MOCK") == "1"


@st.cache_data(show_spinner=False)
def model_version_light() -> str:
    """Phiên bản mô hình đọc từ file cấu hình, không phải nạp mô hình (cho Dashboard)."""
    if is_mock():
        return "mock"
    cfg = ROOT / "models" / "phobert-absa" / "label_config.json"
    return json.loads(cfg.read_text(encoding="utf-8")).get("model_version", "?") if cfg.exists() else "chưa có"


@st.cache_data(show_spinner=False)
def topic_table() -> pd.DataFrame:
    """topic_id, name, keywords (đọc từ reports/topics_bertopic.csv, không phải nạp BERTopic)."""
    t = pd.read_csv(ROOT / "reports" / "topics_bertopic.csv", encoding="utf-8-sig")
    t["keywords"] = t["top_words"].str.replace("_", " ")
    return t[["topic_id", "name", "keywords"]]


def topic_name_map() -> dict[int, str]:
    return {**dict(zip(topic_table()["topic_id"], topic_table()["name"])), -1: NO_TOPIC_NAME}


def sidebar_model_info() -> None:
    with st.sidebar:
        if is_mock():
            st.warning("Đang chạy **mô hình giả (MOCK)**: kết quả ngẫu nhiên, chỉ để thử giao diện.")
        st.caption(f"Mô hình: `{model_version_light()}`")
        if remote_assets.enabled():
            st.info("Bản demo trực tuyến: dữ liệu bạn tải lên chỉ lưu tạm, sẽ mất khi máy chủ khởi động lại.")


def source_label(source: str) -> str:
    return SAMPLE_LABEL if source == db.SAMPLE_SOURCE else f"Tải lên: {source}"


# ----------------------------------------------------------------------
# Thẻ khía cạnh (Phân tích nhanh)
# ----------------------------------------------------------------------
def aspect_cards_html(aspects: list[dict]) -> str:
    """Danh sách khía cạnh (từ ReviewAnalyzer.analyze) → HTML các thẻ màu."""
    cards = []
    for a in aspects:
        fg, bg = CARD_STYLE[a["sentiment"]]
        unsure = " · chưa chắc" if a["confidence"] < 0.6 else ""
        cards.append(
            f'<div style="background:{bg};color:{fg};border:1px solid {fg}33;border-radius:10px;'
            f'padding:10px 14px;min-width:150px">'
            f'<div style="font-size:0.95rem;font-weight:600">{html.escape(a["aspect_vi"])}</div>'
            f'<div style="font-size:1.05rem;font-weight:700;margin-top:2px">{SENTIMENT_LABEL[a["sentiment"]]}</div>'
            f'<div style="font-size:0.78rem;opacity:0.85;margin-top:2px">'
            f'độ tin cậy {a["confidence"]:.0%}{unsure}</div></div>')
    return f'<div style="display:flex;flex-wrap:wrap;gap:10px;margin:6px 0 4px">{"".join(cards)}</div>'


# ----------------------------------------------------------------------
# Review tiêu biểu (Dashboard, So sánh)
# ----------------------------------------------------------------------
def md_escape(text: str) -> str:
    """Hiển thị nội dung review nguyên văn trong markdown (không để ký tự đặc biệt thành định dạng)."""
    return re.sub(r"([\\`*_{}\[\]<>()#+\-.!|~$])", r"\\\1", " ".join(str(text).split()))


def stars_text(s) -> str:
    return "" if pd.isna(s) else "★" * int(s) + "☆" * (5 - int(s))


def representative(rev: pd.DataFrame, pred: pd.DataFrame, aspect: str, label: int, k: int) -> pd.DataFrame:
    """Review tiêu biểu cho (khía cạnh, lớp): độ tin cậy cao, ưu tiên review dài vừa phải (6–60 từ).

    rev, pred: kết quả db.get_reviews / db.get_predictions cùng bộ lọc."""
    p = pred[(pred["aspect"] == aspect) & (pred["label"] == label)]
    r = rev.set_index("review_id").loc[p["review_id"]].assign(confidence=p["confidence"].values)
    words = r["content"].str.split().str.len()
    r = r.assign(ok_len=words.between(6, 60)).sort_values(["ok_len", "confidence"], ascending=False)
    return r.head(k)


def show_review(row, with_product: bool = True) -> None:
    meta = [stars_text(row["stars"])]
    if with_product and pd.notna(row["product_name"]):
        meta.append(row["product_name"])
    st.markdown(f"> {md_escape(row['content'])}")
    if any(meta):
        st.caption(" · ".join(x for x in meta if x))


def legend_html() -> str:
    items = [f'<span style="display:inline-block;width:10px;height:10px;border-radius:2px;'
             f'background:{CARD_STYLE[s][0]};margin:0 4px 0 12px"></span>{SENTIMENT_LABEL[s]}'
             for s in ("positive", "neutral", "negative")]
    return f'<div style="font-size:0.8rem;opacity:0.75">{"".join(items)}</div>'


# ----------------------------------------------------------------------
# Biểu đồ
# ----------------------------------------------------------------------
def chart_colors() -> dict:
    theme = getattr(getattr(st.context, "theme", None), "type", None) or "light"
    return CHART_COLORS["dark" if theme == "dark" else "light"]


def style_figure(fig, height: int, c: dict | None = None, legend: bool = False):
    """Kiểu chung: nền trong suốt, lưới mảnh, chữ màu chữ (không mang màu dữ liệu), số kiểu Việt Nam."""
    c = c or chart_colors()
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=8 if not legend else 36, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family='system-ui, -apple-system, "Segoe UI", sans-serif', size=13, color=c["text"]),
        separators=",.", showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None, font=dict(color=c["text2"])),
        hoverlabel=dict(font_size=13),
    )
    # automargin: chừa chỗ cho tên khía cạnh / nhãn trục, không để bị cắt
    fig.update_xaxes(gridcolor=c["grid"], gridwidth=1, zerolinecolor=c["axis"], zerolinewidth=1,
                     tickfont=dict(color=c["text2"]), title_font=dict(color=c["text2"], size=12),
                     automargin=True, title_standoff=10)
    fig.update_yaxes(gridcolor=c["grid"], gridwidth=1, zerolinecolor=c["axis"], zerolinewidth=1,
                     tickfont=dict(color=c["text2"]), title_font=dict(color=c["text2"], size=12),
                     automargin=True, ticksuffix="  ")
    return fig


PLOTLY_CONFIG = {"displayModeBar": False, "locale": "vi"}


def fmt_int(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def fmt_pct(x, digits: int = 0) -> str:
    return f"{x * 100:.{digits}f}%".replace(".", ",")


__all__ = [n for n in dir() if not n.startswith("_")]
