"""Trang Dashboard: tỷ lệ khen/chê theo khía cạnh, phân bố số sao, chủ đề chính, vấn đề cần chú ý, review tiêu biểu."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from common import (ASPECTS, ASPECT_VI, PLOTLY_CONFIG, SENTIMENT_LABEL, chart_colors, db, fmt_int,  # noqa: E402
                    fmt_pct, get_db, page_setup, representative, show_review, sidebar_model_info,
                    source_label, style_figure, topic_name_map, topic_table)

page_setup("Dashboard")
sidebar_model_info()
conn = get_db()
C = chart_colors()
SENT_OF_LABEL = {1: "positive", 2: "neutral", 3: "negative"}


def nice_step(m: float) -> float:
    raw = max(m, 1) / 4
    p = 10 ** math.floor(math.log10(raw))
    return next(k * p for k in (1, 2, 2.5, 5, 10) if k * p >= raw)


# ----------------------------------------------------------------------
# Bộ lọc (một hàng, phía trên biểu đồ)
# ----------------------------------------------------------------------
st.title("Dashboard")
sources = sorted(db.stats(conn)["sources"], key=lambda s: (s != db.SAMPLE_SOURCE, s))   # dữ liệu mẫu đứng đầu
if not sources:
    st.info("Chưa có dữ liệu. Vào trang **Tải dữ liệu** để tải review lên.")
    st.stop()
default_src = st.session_state.get("dash_source")
f1, f2, f3, f4 = st.columns([1.3, 1, 1.6, 0.9])
source = f1.selectbox("Bộ dữ liệu", sources, format_func=source_label,
                      index=sources.index(default_src) if default_src in sources else 0)
st.session_state.dash_source = source
products = db.get_products(conn, sources=[source])
brand_opts = sorted(products["brand"].dropna().unique())
brands = f2.multiselect("Hãng", brand_opts, placeholder="Tất cả", disabled=not brand_opts)
prod_pool = products[products["brand"].isin(brands)] if brands else products
prod_label = dict(zip(prod_pool["id"], prod_pool["name"] + " (" + prod_pool["n_reviews"].astype(str) + ")"))
product_ids = f3.multiselect("Sản phẩm", list(prod_label), format_func=prod_label.get, placeholder="Tất cả",
                             disabled=not prod_label)
stars = f4.multiselect("Số sao", [5, 4, 3, 2, 1], format_func=lambda s: f"{s} ★", placeholder="Tất cả")

filters = dict(sources=[source], brands=brands or None, product_ids=product_ids or None, stars=stars or None)
rev = db.get_reviews(conn, **filters)
pred = db.get_predictions(conn, **filters)
if rev.empty:
    st.info("Không có review nào khớp bộ lọc.")
    st.stop()

# ----------------------------------------------------------------------
# Chỉ số tổng quan
# ----------------------------------------------------------------------
neg = pred[pred["label"] == 3]
counts = (pred.pivot_table(index="aspect", columns="label", values="review_id", aggfunc="count")
          .reindex(index=ASPECTS, columns=[1, 2, 3]).fillna(0).astype(int))
counts.columns = ["positive", "neutral", "negative"]
counts["total"] = counts.sum(axis=1)
worst = counts["negative"].idxmax() if counts["negative"].sum() else None

k1, k2, k3, k4 = st.columns(4)
k1.metric("Số review", fmt_int(len(rev)))
k2.metric("Số sao trung bình", f"{rev['stars'].mean():.1f} ★".replace(".", ",") if rev["stars"].notna().any() else "—")
k3.metric("Review có lời chê", fmt_pct(neg["review_id"].nunique() / len(rev)),
          help="Tỷ lệ review có ít nhất một khía cạnh bị chê.")
k4.metric("Bị chê nhiều nhất", ASPECT_VI[worst] if worst else "—",
          help=f"{fmt_int(counts.loc[worst, 'negative'])} lượt chê" if worst else None)

# ----------------------------------------------------------------------
# Khen / chê theo khía cạnh: thanh phân kỳ (chê bên trái, khen bên phải, trung tính ở giữa)
# ----------------------------------------------------------------------
st.subheader("Khách khen, chê khía cạnh nào")
mode = st.radio("Hiển thị", ["Số lượt nhắc", "Tỷ lệ trong số lượt nhắc"], horizontal=True,
                label_visibility="collapsed")
data = counts[counts["total"] > 0].sort_values("total", ascending=True)     # lớn nhất ở trên
missing = [ASPECT_VI[a] for a in ASPECTS if counts.loc[a, "total"] == 0]
if data.empty:
    st.info("Không có review nào nhắc tới khía cạnh cụ thể trong phạm vi đang lọc.")
else:
    pct = mode != "Số lượt nhắc"
    val = data[["positive", "neutral", "negative"]].div(data["total"], axis=0) * 100 if pct \
        else data[["positive", "neutral", "negative"]]
    y = [ASPECT_VI[a] for a in data.index]
    share = data[["positive", "neutral", "negative"]].div(data["total"], axis=0)
    custom = [[fmt_int(r.positive), fmt_pct(share.loc[a, "positive"]), fmt_int(r.neutral),
               fmt_pct(share.loc[a, "neutral"]), fmt_int(r.negative), fmt_pct(share.loc[a, "negative"]),
               fmt_int(r.total)] for a, r in data.iterrows()]
    hover = ("<b>%{y}</b><br>Khen: %{customdata[0]} (%{customdata[1]})<br>Trung tính: %{customdata[2]} "
             "(%{customdata[3]})<br>Chê: %{customdata[4]} (%{customdata[5]})<br>Tổng lượt nhắc: "
             "%{customdata[6]}<extra></extra>")
    gap = dict(width=2, color=C["surface"])
    fig = go.Figure()
    # Thứ tự trace: phần trung tính sát trục trước, rồi chê / khen ra hai phía
    fig.add_bar(y=y, x=-val["neutral"] / 2, orientation="h", name=SENTIMENT_LABEL["neutral"],
                marker=dict(color=C["neutral"], line=gap), legendgroup="neu", legendrank=2,
                customdata=custom, hovertemplate=hover)
    fig.add_bar(y=y, x=val["neutral"] / 2, orientation="h", name=SENTIMENT_LABEL["neutral"],
                marker=dict(color=C["neutral"], line=gap), legendgroup="neu", showlegend=False,
                customdata=custom, hovertemplate=hover)
    fig.add_bar(y=y, x=-val["negative"], orientation="h", name=SENTIMENT_LABEL["negative"],
                marker=dict(color=C["negative"], line=gap, cornerradius=4), legendrank=1,
                customdata=custom, hovertemplate=hover)
    fig.add_bar(y=y, x=val["positive"], orientation="h", name=SENTIMENT_LABEL["positive"],
                marker=dict(color=C["positive"], line=gap, cornerradius=4), legendrank=3,
                customdata=custom, hovertemplate=hover)
    # Nhãn số ở hai đầu (một số mỗi đầu): lượt chê bên trái, lượt khen bên phải
    left = -(val["negative"] + val["neutral"] / 2)
    right = val["positive"] + val["neutral"] / 2
    lab = (lambda v: f"{v:.0f}%") if pct else fmt_int
    for yi, a in zip(y, data.index):
        if data.loc[a, "negative"]:
            fig.add_annotation(x=left[a], y=yi, text=lab(val.loc[a, "negative"]), xanchor="right",
                               showarrow=False, xshift=-4, font=dict(size=12, color=C["text2"]))
        if data.loc[a, "positive"]:
            fig.add_annotation(x=right[a], y=yi, text=lab(val.loc[a, "positive"]), xanchor="left",
                               showarrow=False, xshift=4, font=dict(size=12, color=C["text2"]))
    m = max(left.abs().max(), right.max())
    step = 25 if pct else nice_step(m)
    k = int(m // step)                                   # vạch chia không vượt quá giá trị lớn nhất
    ticks = [i * step for i in range(-k, k + 1)]
    fig.update_layout(barmode="relative", bargap=0.4)
    fig.update_xaxes(range=[-m * 1.16, m * 1.16], tickvals=ticks,
                     ticktext=[(f"{abs(t):.0f}%" if pct else fmt_int(abs(t))) for t in ticks],
                     title_text="← Chê        Khen →")
    fig.update_yaxes(showgrid=False)
    style_figure(fig, height=44 * len(data) + 90, c=C, legend=True)
    st.plotly_chart(fig, config=PLOTLY_CONFIG, theme=None, key="aspect_chart")
    note = "Mỗi review có thể nhắc nhiều khía cạnh. Trung tính chia đều hai bên trục."
    if missing:
        note += f" Không có review nào nhắc: {', '.join(missing)}."
    st.caption(note)
    with st.expander("Bảng số liệu"):
        t = data.sort_values("total", ascending=False)
        st.dataframe(pd.DataFrame({
            "Khía cạnh": [ASPECT_VI[a] for a in t.index], "Khen": t["positive"], "Trung tính": t["neutral"],
            "Chê": t["negative"], "Tổng lượt nhắc": t["total"],
            "Tỷ lệ chê": (t["negative"] / t["total"]).map(fmt_pct)}), hide_index=True, width="stretch")

# ----------------------------------------------------------------------
# Số sao | Chủ đề
# ----------------------------------------------------------------------
left_col, right_col = st.columns([1, 1.5])
with left_col:
    st.subheader("Phân bố số sao")
    s = rev["stars"].dropna().astype(int)
    if s.empty:
        st.info("Dữ liệu không có số sao.")
    else:
        sc = s.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0)
        fig = go.Figure(go.Bar(
            x=[f"{i} ★" for i in sc.index], y=sc.values, marker=dict(color=C["accent"], cornerradius=4),
            text=[fmt_int(v) for v in sc.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=C["text2"]),
            customdata=[fmt_pct(v / sc.sum()) for v in sc.values],
            hovertemplate="%{x}: %{text} review (%{customdata})<extra></extra>"))
        fig.update_layout(bargap=0.72)
        fig.update_yaxes(title_text="Số review", rangemode="tozero", tickformat=",d")
        fig.update_xaxes(showgrid=False)
        style_figure(fig, height=300, c=C)
        st.plotly_chart(fig, config=PLOTLY_CONFIG, theme=None, key="stars_chart")
        if rev["stars"].isna().any():
            st.caption(f"{fmt_int(rev['stars'].isna().sum())} review không có số sao.")

with right_col:
    st.subheader("Chủ đề chính")
    names = topic_name_map()
    tt = topic_table().set_index("topic_id")
    tc = rev.loc[rev["topic_id"] >= 0, "topic_id"].value_counts()
    if tc.empty:
        st.info("Chưa có chủ đề (dữ liệu được phân tích khi tắt chủ đề, hoặc review quá ngắn).")
    else:
        tc = tc.sort_values(ascending=True)
        has_neg = set(neg["review_id"])
        neg_share = {t: rev.loc[rev["topic_id"] == t, "review_id"].isin(has_neg).mean() for t in tc.index}
        fig = go.Figure(go.Bar(
            y=[names.get(t, str(t)) for t in tc.index], x=tc.values, orientation="h",
            marker=dict(color=C["accent"], cornerradius=4),
            text=[fmt_int(v) for v in tc.values], textposition="outside", cliponaxis=False,
            textfont=dict(color=C["text2"]),
            customdata=[[fmt_pct(v / len(rev)), tt["keywords"].get(t, ""), fmt_pct(neg_share[t])]
                        for t, v in tc.items()],
            hovertemplate="<b>%{y}</b><br>%{x} review (%{customdata[0]})<br>Có lời chê: %{customdata[2]}"
                          "<br>Từ khóa: %{customdata[1]}<extra></extra>"))
        fig.update_layout(bargap=0.4)
        fig.update_xaxes(title_text="Số review", range=[0, tc.max() * 1.15], tickformat=",d")
        fig.update_yaxes(showgrid=False)
        style_figure(fig, height=max(300, 34 * len(tc) + 60), c=C)
        st.plotly_chart(fig, config=PLOTLY_CONFIG, theme=None, key="topic_chart")
        n_none = int((rev["topic_id"] < 0).sum())
        if n_none:
            st.caption(f"{fmt_int(n_none)} review quá ngắn (ví dụ chỉ “ok”, “tốt”) không xếp vào chủ đề nào.")
        with st.expander("Từ khóa các chủ đề"):
            tcd = tc.sort_values(ascending=False)
            st.dataframe(pd.DataFrame({
                "Chủ đề": [names.get(t, str(t)) for t in tcd.index], "Số review": tcd.values,
                "Có lời chê": [fmt_pct(neg_share[t]) for t in tcd.index],
                "Từ khóa": [tt["keywords"].get(t, "") for t in tcd.index]}), hide_index=True, width="stretch")


# ----------------------------------------------------------------------
# Vấn đề cần chú ý + review tiêu biểu
# ----------------------------------------------------------------------
st.subheader("Vấn đề cần chú ý")
top_neg = counts[counts["negative"] > 0].sort_values("negative", ascending=False).head(3)
if top_neg.empty:
    st.success("Không có khía cạnh nào bị chê trong phạm vi đang lọc.")
else:
    st.caption("Ba khía cạnh bị chê nhiều nhất, kèm review tiêu biểu.")
    for col, (a, r) in zip(st.columns(len(top_neg)), top_neg.iterrows()):
        with col.container(border=True):
            st.markdown(f"**{ASPECT_VI[a]}**")
            st.caption(f"{fmt_int(r.negative)} lượt chê · {fmt_pct(r.negative / r.total)} số lượt nhắc")
            for _, row in representative(rev, pred, a, 3, 2).iterrows():
                show_review(row)

st.subheader("Xem review theo khía cạnh")
c1, c2 = st.columns([1, 2])
mentioned = [a for a in ASPECTS if counts.loc[a, "total"] > 0]
if not mentioned:
    st.info("Không có review nào nhắc tới khía cạnh cụ thể.")
else:
    aspect = c1.selectbox("Khía cạnh", mentioned, format_func=ASPECT_VI.get,
                          index=mentioned.index(worst) if worst in mentioned else 0)
    sent = c2.radio("Cảm xúc", ["negative", "positive", "neutral"], horizontal=True,
                    format_func=lambda s: f"{SENTIMENT_LABEL[s]} ({fmt_int(counts.loc[aspect, s])})")
    label = {v: k for k, v in SENT_OF_LABEL.items()}[sent]
    sample = representative(rev, pred, aspect, label, 10**9)
    if sample.empty:
        st.write("Không có review nào.")
    else:
        for _, row in sample.head(5).iterrows():
            show_review(row)
        if len(sample) > 5:
            with st.expander(f"Xem tất cả {fmt_int(len(sample))} review"):
                st.dataframe(sample.reset_index()[["content", "product_name", "stars", "confidence"]].rename(
                    columns={"content": "Nội dung", "product_name": "Sản phẩm", "stars": "Số sao",
                             "confidence": "Độ tin cậy"}), hide_index=True, width="stretch")
