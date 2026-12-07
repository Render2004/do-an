"""Trang So sánh: đặt hai sản phẩm cạnh nhau, xem máy nào được khen nhiều hơn ở khía cạnh nào.

Độ đo cho mỗi khía cạnh: tỷ lệ khen = lượt khen / lượt nhắc (khen + trung tính + chê) của từng máy.
- Chỉ so sánh khía cạnh mà CẢ HAI máy có ít nhất MIN_MENTIONS lượt nhắc; còn lại ghi "ít dữ liệu".
- Chênh lệch từ MARGIN (điểm phần trăm) trở lên mới kết luận "hơn"; nhỏ hơn thì coi là tương đương.

Biểu đồ dumbbell: mỗi khía cạnh một hàng, hai chấm (máy A tím, máy B cam) nối bằng đoạn thẳng.
Hai màu phân loại khác màu khen/chê (xem CHART_COLORS trong common.py); nhãn số ghi kèm chữ A/B
nên không phải dựa vào màu để biết chấm nào của máy nào.
"""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from common import (ASPECTS, ASPECT_VI, PLOTLY_CONFIG, SENTIMENT_LABEL, chart_colors, db, fmt_int,  # noqa: E402
                    fmt_pct, get_db, md_escape, page_setup, representative, show_review, sidebar_model_info,
                    source_label, style_figure)

MIN_MENTIONS = 5        # số lượt nhắc tối thiểu ở mỗi máy để so sánh một khía cạnh
MARGIN = 0.10           # chênh lệch tỷ lệ khen tối thiểu để nói máy này "hơn"
SENTIMENTS = ["positive", "neutral", "negative"]
LABEL_OF = {"positive": 1, "neutral": 2, "negative": 3}
SIDES = ("A", "B")

page_setup("So sánh")
sidebar_model_info()
conn = get_db()
C = chart_colors()
COLOR = {"A": C["series_a"], "B": C["series_b"]}


def dot(color: str) -> str:
    return (f'<span style="display:inline-block;width:11px;height:11px;border-radius:50%;'
            f'background:{color};margin-right:6px"></span>')


def name_md(text: str) -> str:
    """Tên sản phẩm an toàn khi đưa vào markdown có bật HTML."""
    return md_escape(html.escape(str(text), quote=False))


def aspect_counts(pred: pd.DataFrame) -> pd.DataFrame:
    """Số lượt khen / trung tính / chê theo khía cạnh (đủ 10 khía cạnh), kèm tỷ lệ khen, tỷ lệ chê."""
    t = pd.DataFrame(0, index=ASPECTS, columns=SENTIMENTS)
    for (aspect, sentiment), n in pred.groupby(["aspect", "sentiment"]).size().items():
        t.loc[aspect, sentiment] = n
    t["total"] = t[SENTIMENTS].sum(axis=1)
    mentioned = t["total"].where(t["total"] > 0)
    t["pos_rate"] = t["positive"] / mentioned
    t["neg_rate"] = t["negative"] / mentioned
    return t


# ----------------------------------------------------------------------
# Chọn bộ dữ liệu và hai sản phẩm
# ----------------------------------------------------------------------
st.title("So sánh hai sản phẩm")
st.caption("Chọn hai sản phẩm để xem khách khen máy nào nhiều hơn ở từng khía cạnh.")

sources = sorted(db.stats(conn)["sources"], key=lambda s: (s != db.SAMPLE_SOURCE, s))   # dữ liệu mẫu đứng đầu
if not sources:
    st.info("Chưa có dữ liệu. Vào trang **Tải dữ liệu** để tải review lên.")
    st.stop()
default_src = st.session_state.get("dash_source")          # dùng chung lựa chọn với Dashboard
src_col, _ = st.columns([1.3, 2.7])
source = src_col.selectbox("Bộ dữ liệu", sources, format_func=source_label,
                           index=sources.index(default_src) if default_src in sources else 0)
st.session_state.dash_source = source

products = (db.get_products(conn, sources=[source])
            .sort_values(["n_reviews", "name"], ascending=[False, True]).reset_index(drop=True))
if len(products) < 2:
    st.info("Bộ dữ liệu này có ít hơn 2 sản phẩm (hoặc file tải lên không có cột sản phẩm), nên chưa so sánh được.")
    st.stop()

NAME = dict(zip(products["id"], products["name"]))
BRAND = dict(zip(products["id"], products["brand"]))
OPTION_LABEL = dict(zip(products["id"], products["name"] + " (" + products["n_reviews"].map(fmt_int) + " review)"))
BRANDS = sorted(products["brand"].dropna().unique())


def pick_product(side: str, col, default_id: int, avoid: int | None = None) -> int:
    """Chọn hãng rồi chọn sản phẩm (sắp theo số review giảm dần)."""
    with col:
        st.markdown(f"{dot(COLOR[side])}**Máy {side}**", unsafe_allow_html=True)
        c1, c2 = st.columns([1, 2])
        brand = c1.selectbox("Hãng", ["Tất cả"] + BRANDS, key=f"cmp_brand_{side}_{source}",
                             disabled=not BRANDS)
        pool = products if brand == "Tất cả" else products[products["brand"] == brand]
        ids = pool["id"].tolist()
        if default_id not in ids:                      # đổi hãng: lấy máy nhiều review nhất, tránh trùng máy kia
            default_id = next((i for i in ids if i != avoid), ids[0])
        return c2.selectbox("Sản phẩm", ids, index=ids.index(default_id), format_func=OPTION_LABEL.get,
                            key=f"cmp_prod_{side}_{source}_{brand}")


col_a, col_b = st.columns(2, gap="large")
pid = {"A": pick_product("A", col_a, int(products.at[0, "id"]))}
pid["B"] = pick_product("B", col_b, int(products.at[1, "id"]), avoid=pid["A"])
if pid["A"] == pid["B"]:
    st.warning("Hai bên đang là cùng một sản phẩm. Hãy chọn sản phẩm khác cho máy B.")
    st.stop()

rev_all = db.get_reviews(conn, sources=[source], product_ids=list(pid.values()))
pred_all = db.get_predictions(conn, sources=[source], product_ids=list(pid.values()))
rev = {s: rev_all[rev_all["product_id"] == pid[s]] for s in SIDES}
pred = {s: pred_all[pred_all["product_id"] == pid[s]] for s in SIDES}
cnt = {s: aspect_counts(pred[s]) for s in SIDES}
name = {s: NAME[pid[s]] for s in SIDES}
label = {s: f"{dot(COLOR[s])}**{name_md(name[s])}**" for s in SIDES}

# ----------------------------------------------------------------------
# Chỉ số tổng quan của từng máy
# ----------------------------------------------------------------------
for side, col in zip(SIDES, st.columns(2, gap="large")):
    r = rev[side]
    with col.container(border=True):
        st.markdown(label[side], unsafe_allow_html=True)
        brand = BRAND[pid[side]]
        st.caption(f"Máy {side}" + (f" · {brand}" if isinstance(brand, str) else ""))
        m1, m2, m3 = st.columns(3)
        m1.metric("Số review", fmt_int(len(r)))
        m2.metric("Sao trung bình", f"{r['stars'].mean():.1f} ★".replace(".", ",") if r["stars"].notna().any()
                  else "—")
        m3.metric("Có lời chê", fmt_pct(pred[side].loc[pred[side]["label"] == 3, "review_id"].nunique() / len(r)),
                  help="Tỷ lệ review có ít nhất một khía cạnh bị chê.")

# ----------------------------------------------------------------------
# Tỷ lệ khen theo khía cạnh: tóm tắt + dumbbell
# ----------------------------------------------------------------------
st.subheader("Khía cạnh nào được khen nhiều hơn")
enough = (cnt["A"]["total"] >= MIN_MENTIONS) & (cnt["B"]["total"] >= MIN_MENTIONS)
diff = (cnt["A"]["pos_rate"] - cnt["B"]["pos_rate"])[enough]
mentioned_any = cnt["A"]["total"] + cnt["B"]["total"] > 0
few = [ASPECT_VI[a] for a in ASPECTS if mentioned_any[a] and not enough[a]]

if diff.empty:
    st.info(f"Không có khía cạnh nào được cả hai máy nhắc tới từ {MIN_MENTIONS} lượt trở lên, "
            "nên chưa đủ dữ liệu để so sánh.")
else:
    def points(s: pd.Series) -> str:
        return ", ".join(f"{ASPECT_VI[a]} (+{v * 100:.0f} điểm)" for a, v in s.items())

    better_a = diff[diff >= MARGIN].sort_values(ascending=False)
    better_b = (-diff)[-diff >= MARGIN].sort_values(ascending=False)
    similar = [ASPECT_VI[a] for a in diff.index if abs(diff[a]) < MARGIN]
    lines = []
    for side, s in (("A", better_a), ("B", better_b)):
        if len(s):
            lines.append(f"- {label[side]} được khen nhiều hơn ở: {points(s)}.")
    if similar:
        lines.append(f"- Tương đương (chênh dưới {MARGIN * 100:.0f} điểm): {', '.join(similar)}.")
    st.markdown("\n".join(lines), unsafe_allow_html=True)

    order = diff.sort_values().index                       # A hơn nhiều nhất ở trên cùng
    y = [ASPECT_VI[a] for a in order]
    rate = {s: cnt[s].loc[order, "pos_rate"] * 100 for s in SIDES}
    fig = go.Figure()
    xs, ys = [], []
    for yi, va, vb in zip(y, rate["A"], rate["B"]):
        xs += [va, vb, None]
        ys += [yi, yi, None]
    fig.add_scatter(x=xs, y=ys, mode="lines", line=dict(color=C["axis"], width=2), hoverinfo="skip",
                    showlegend=False)
    hover = ("<b>%{y}</b> · %{customdata[0]}<br>Khen: %{customdata[1]} (%{customdata[2]} / %{customdata[5]} "
             "lượt nhắc)<br>Trung tính: %{customdata[3]} · Chê: %{customdata[4]}<extra></extra>")
    for side in SIDES:
        t = cnt[side].loc[order]
        custom = [[name[side], fmt_pct(r.pos_rate), fmt_int(r.positive), fmt_int(r.neutral), fmt_int(r.negative),
                   fmt_int(r.total)] for _, r in t.iterrows()]
        fig.add_scatter(x=rate[side], y=y, mode="markers", name=f"{side} · {name[side]}",
                        marker=dict(size=13, color=COLOR[side], line=dict(width=2, color=C["surface"])),
                        customdata=custom, hovertemplate=hover)
    # Nhãn số kèm chữ A/B: giá trị nhỏ hơn ghi bên trái, lớn hơn ghi bên phải (không chồng lên nhau)
    for yi, va, vb in zip(y, rate["A"], rate["B"]):
        (lo_side, lo), (hi_side, hi) = sorted([("A", va), ("B", vb)], key=lambda p: p[1])
        for side, x, anchor, shift in ((lo_side, lo, "right", -10), (hi_side, hi, "left", 10)):
            fig.add_annotation(x=x, y=yi, text=f"{side} {x:.0f}%", xanchor=anchor, xshift=shift,
                               showarrow=False, font=dict(size=12, color=C["text2"]))
    fig.update_xaxes(range=[-16, 116], tickvals=[0, 25, 50, 75, 100],
                     ticktext=["0%", "25%", "50%", "75%", "100%"], title_text="Tỷ lệ khen trong số lượt nhắc",
                     zeroline=False)
    fig.update_yaxes(showgrid=False)
    style_figure(fig, height=46 * len(y) + 100, c=C, legend=True)
    alt = (f"Tỷ lệ khen theo khía cạnh của {name['A']} (A) và {name['B']} (B). "
           + (f"A hơn ở {', '.join(ASPECT_VI[a] for a in better_a.index)}. " if len(better_a) else "")
           + (f"B hơn ở {', '.join(ASPECT_VI[a] for a in better_b.index)}." if len(better_b) else ""))
    st.plotly_chart(fig, config=PLOTLY_CONFIG, theme=None, key="compare_chart", alt=alt.strip())

note = (f"Tỷ lệ khen = lượt khen / lượt nhắc khía cạnh đó (khen + trung tính + chê) của từng máy. "
        f"Chỉ so sánh khía cạnh mà mỗi máy có ít nhất {MIN_MENTIONS} lượt nhắc.")
if few:
    note += f" Ít dữ liệu, chưa so sánh: {', '.join(few)}."
st.caption(note)

if mentioned_any.any():
    with st.expander("Bảng số liệu"):
        rows = []
        for a in [a for a in ASPECTS if mentioned_any[a]]:
            row = {"Khía cạnh": ASPECT_VI[a]}
            for s in SIDES:
                t = cnt[s].loc[a]
                row[f"{s}: lượt nhắc"] = int(t["total"])
                row[f"{s}: khen"] = fmt_pct(t["pos_rate"]) if t["total"] else "—"
                row[f"{s}: chê"] = fmt_pct(t["neg_rate"]) if t["total"] else "—"
            row["Chênh lệch tỷ lệ khen (A − B)"] = (f"{diff[a] * 100:+.0f} điểm" if a in diff.index
                                                     else "ít dữ liệu")
            rows.append(row)
        st.caption(f"A = {name['A']} · B = {name['B']}")
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

# ----------------------------------------------------------------------
# Review tiêu biểu mỗi bên
# ----------------------------------------------------------------------
st.subheader("Review tiêu biểu")
mentioned = [a for a in ASPECTS if mentioned_any[a]]
if not mentioned:
    st.info("Hai sản phẩm này không có review nào nhắc tới khía cạnh cụ thể.")
    st.stop()
default_aspect = diff.abs().idxmax() if not diff.empty else \
    max(mentioned, key=lambda a: cnt["A"].at[a, "total"] + cnt["B"].at[a, "total"])
c1, c2 = st.columns([1, 2], vertical_alignment="bottom")
aspect = c1.selectbox("Khía cạnh", mentioned, index=mentioned.index(default_aspect), format_func=ASPECT_VI.get)
sent = c2.segmented_control("Cảm xúc", SENTIMENTS, default="negative", required=True,
                            format_func=SENTIMENT_LABEL.get)
for side, col in zip(SIDES, st.columns(2, gap="large")):
    with col:
        st.markdown(label[side], unsafe_allow_html=True)
        n = cnt[side].at[aspect, sent]
        st.caption(f"{fmt_int(n)} lượt {SENTIMENT_LABEL[sent].lower()} về {ASPECT_VI[aspect].lower()}"
                   + (f" ({fmt_pct(n / cnt[side].at[aspect, 'total'])} số lượt nhắc)" if n else ""))
        sample = representative(rev[side], pred[side], aspect, LABEL_OF[sent], 3)
        if sample.empty:
            st.write("Không có review nào.")
        for _, row in sample.iterrows():
            show_review(row, with_product=False)
