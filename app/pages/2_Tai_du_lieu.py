"""Trang Tải dữ liệu: tải CSV/Excel → chọn cột → phân tích hàng loạt → xem trước, tải kết quả, lưu vào hệ thống."""
import io
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from common import (ASPECTS, ASPECT_VI, SENTIMENT_LABEL, db, fmt_int, get_analyzer, get_db,  # noqa: E402
                    page_setup, sidebar_model_info)
from upload_utils import MAX_ROWS, TEMPLATE, guess_columns, parse_stars, read_uploaded  # noqa: E402

page_setup("Tải dữ liệu")
sidebar_model_info()

NONE = "(không có)"
CLASS_TEXT = {0: "", 1: SENTIMENT_LABEL["positive"], 2: SENTIMENT_LABEL["neutral"], 3: SENTIMENT_LABEL["negative"]}
SEC_PER_REVIEW = {True: 0.10, False: 0.04}     # đo trên CPU (README.md, inference.py --benchmark)

st.title("Tải dữ liệu")
st.write("Tải lên file review xuất từ trang quản lý shop (**CSV** hoặc **Excel .xlsx**). Hệ thống phân tích "
         "từng review, cho tải kết quả về và lưu lại để xem trên Dashboard.")
st.download_button("Tải file mẫu (CSV)", TEMPLATE.to_csv(index=False).encode("utf-8-sig"),
                   file_name="mau_review.csv", mime="text/csv")

# ----------------------------------------------------------------------
# 1. Đọc file
# ----------------------------------------------------------------------
up = st.file_uploader("Chọn file", type=["csv", "txt", "xlsx"], key="up_file",
                      help=f"Dòng đầu là tên cột, mỗi dòng sau là một review. Tối đa {fmt_int(MAX_ROWS)} dòng mỗi lần.")
if up is None:
    for k in ("up_df", "up_result", "up_key", "up_error"):
        st.session_state.pop(k, None)
else:
    key = (up.name, up.size)
    if st.session_state.get("up_key") != key:            # file mới: đọc lại, xóa kết quả cũ
        st.session_state.up_key = key
        st.session_state.pop("up_result", None)
        try:
            st.session_state.up_df = read_uploaded(up.name, up.getvalue())
            st.session_state.pop("up_error", None)
        except ValueError as e:
            st.session_state.pop("up_df", None)
            st.session_state.up_error = str(e)

if st.session_state.get("up_error"):
    st.error(st.session_state.up_error)

df = st.session_state.get("up_df")
if df is not None:
    st.caption(f"`{up.name}`: {fmt_int(len(df))} dòng, {len(df.columns)} cột. Xem trước 5 dòng đầu:")
    st.dataframe(df.head(5), hide_index=True, width="stretch")

    # ------------------------------------------------------------------
    # 2. Chọn cột
    # ------------------------------------------------------------------
    st.subheader("Chọn cột")
    g = guess_columns(df)
    cols = list(df.columns)
    opt = [NONE] + cols
    c1, c2, c3, c4 = st.columns(4)
    content_col = c1.selectbox("Nội dung review (bắt buộc)", cols, index=cols.index(g["content"]))
    product_col = c2.selectbox("Sản phẩm", opt, index=opt.index(g["product"] or NONE))
    brand_col = c3.selectbox("Hãng", opt, index=opt.index(g["brand"] or NONE))
    stars_col = c4.selectbox("Số sao", opt, index=opt.index(g["stars"] or NONE))
    chosen = [c for c in (content_col, product_col, brand_col, stars_col) if c != NONE]
    if len(chosen) != len(set(chosen)):
        st.warning("Một cột đang được chọn cho nhiều vai trò, hãy kiểm tra lại.")

    texts = df[content_col]
    blank = texts.isna() | (texts.astype(str).str.strip() == "")
    work = df[~blank]
    if len(work) > MAX_ROWS:
        st.warning(f"File có {fmt_int(len(work))} review, mỗi lần chỉ phân tích {fmt_int(MAX_ROWS)} dòng đầu.")
        work = work.head(MAX_ROWS)
    with_topic = st.toggle("Phân tích chủ đề", value=True,
                           help="Tắt để chạy nhanh hơn khoảng 2,5 lần (chỉ phân tích khía cạnh).")
    est = len(work) * SEC_PER_REVIEW[with_topic]
    info = f"Sẽ phân tích **{fmt_int(len(work))}** review"
    if blank.any():
        info += f" (bỏ {fmt_int(blank.sum())} dòng trống ở cột nội dung)"
    st.markdown(info + f". Ước tính khoảng {max(1, round(est / 60))} phút trên CPU." if est > 60
                else info + f". Ước tính dưới {max(5, round(est / 5) * 5 + 5)} giây.")

    # ------------------------------------------------------------------
    # 3. Phân tích
    # ------------------------------------------------------------------
    if st.button("Phân tích", type="primary", disabled=work.empty):
        an = get_analyzer()
        an.use_topic = with_topic
        bar = st.progress(0.0, text="Đang phân tích…")
        start = time.perf_counter()

        def on_progress(done, total):
            el = time.perf_counter() - start
            bar.progress(done / total, text=f"Đã phân tích {fmt_int(done)}/{fmt_int(total)} review "
                                            f"({el:.0f} giây, còn khoảng {el / done * (total - done):.0f} giây)")

        try:
            pred = an.analyze_batch(work[content_col].astype(str).tolist(), chunk_size=64, progress=on_progress)
        finally:
            an.use_topic = True
        elapsed = time.perf_counter() - start
        bar.empty()
        def clean_col(col):
            # Ô trống → None (không biến thành chuỗi "nan")
            if col == NONE:
                return None
            s = work[col].map(lambda v: None if pd.isna(v) or not str(v).strip() else str(v).strip())
            return s.values

        meta = pd.DataFrame({
            "content": work[content_col].astype(str).values,
            "product_name": clean_col(product_col),
            "brand": clean_col(brand_col),
            "stars": parse_stars(work[stars_col]).values if stars_col != NONE else None,
        })
        # Bảng tải về: giữ mọi cột gốc, thêm cột kết quả dễ đọc
        out = work.reset_index(drop=True).copy()
        out["Khía cạnh (tóm tắt)"] = pred["aspects_vi"].values
        for a in ASPECTS:
            out[ASPECT_VI[a]] = pred[a].map(CLASS_TEXT).values
        out["Số khía cạnh"] = pred["n_aspects"].values
        if with_topic:
            out["Chủ đề"] = pred["topic_name"].values
        st.session_state.up_result = {
            "pred": pred, "meta": meta, "out": out, "elapsed": elapsed, "with_topic": with_topic,
            "n_invalid_stars": int(meta["stars"].isna().sum() - work[stars_col].isna().sum())
            if stars_col != NONE else 0,
        }

# ----------------------------------------------------------------------
# 4. Kết quả
# ----------------------------------------------------------------------
res = st.session_state.get("up_result")
if df is not None and res:
    pred, out = res["pred"], res["out"]
    st.subheader("Kết quả")
    n = len(pred)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Review đã phân tích", fmt_int(n))
    m2.metric("Có nhắc khía cạnh", fmt_int((pred["n_aspects"] > 0).sum()))
    m3.metric("Có ít nhất một lời chê", fmt_int((pred[ASPECTS] == 3).any(axis=1).sum()))
    m4.metric("Thời gian", f"{res['elapsed']:.0f} giây")
    notes = []
    if pred["is_empty"].any():
        notes.append(f"{fmt_int(pred['is_empty'].sum())} review không còn chữ sau khi bỏ emoji/ký hiệu")
    if pred["truncated"].any():
        notes.append(f"{fmt_int(pred['truncated'].sum())} review quá dài, chỉ phân tích 256 token đầu")
    if res["n_invalid_stars"] > 0:
        notes.append(f"{fmt_int(res['n_invalid_stars'])} giá trị số sao không hợp lệ được bỏ trống")
    if notes:
        st.caption(" · ".join(notes) + ".")

    st.dataframe(out.head(200), hide_index=True, width="stretch", height=320)
    if n > 200:
        st.caption(f"Đang hiện 200/{fmt_int(n)} dòng; tải file để xem đủ.")

    stem = Path(up.name).stem
    xbuf = io.BytesIO()
    out.to_excel(xbuf, index=False)
    d1, d2, _ = st.columns([1, 1, 3])
    d1.download_button("Tải kết quả (CSV)", out.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{stem}_phan_tich.csv", mime="text/csv", width="stretch")
    d2.download_button("Tải kết quả (Excel)", xbuf.getvalue(), file_name=f"{stem}_phan_tich.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       width="stretch")

    # ------------------------------------------------------------------
    # 5. Lưu vào hệ thống
    # ------------------------------------------------------------------
    st.subheader("Lưu vào hệ thống")
    conn = get_db()
    existing = db.stats(conn)["sources"]
    name = st.text_input("Tên bộ dữ liệu", value=up.name, max_chars=80,
                         help="Dùng để chọn bộ dữ liệu này trên Dashboard.").strip()
    overwrite = False
    if name in existing:
        overwrite = st.checkbox(f"Đã có bộ dữ liệu “{name}” ({fmt_int(existing[name])} review). Ghi đè?")
    if st.button("Lưu để xem trên Dashboard"):
        if not name:
            st.error("Hãy đặt tên cho bộ dữ liệu.")
        elif name == db.SAMPLE_SOURCE:
            st.error("Tên này dành cho dữ liệu mẫu, hãy chọn tên khác.")
        elif name in existing and not overwrite:
            st.error("Tên đã tồn tại. Đánh dấu “Ghi đè” hoặc đặt tên khác.")
        else:
            if name in existing:
                db.delete_source(conn, name)
            saved = db.save_reviews(conn, res["meta"], pred, source=name,
                                    topic_model="bertopic-k10" if res["with_topic"] else None)
            st.session_state.dash_source = name              # Dashboard mở sẵn bộ dữ liệu này
            st.success(f"Đã lưu {fmt_int(saved)} review vào “{name}”. Mở trang **Dashboard** để xem tổng quan.")

# ----------------------------------------------------------------------
# Quản lý dữ liệu đã tải lên
# ----------------------------------------------------------------------
uploads = {s: k for s, k in db.stats(get_db())["sources"].items() if s != db.SAMPLE_SOURCE}
if uploads:
    with st.expander(f"Dữ liệu đã lưu ({len(uploads)} bộ)"):
        for s, k in uploads.items():
            a, b = st.columns([4, 1])
            a.write(f"**{s}**: {fmt_int(k)} review")
            if b.button("Xóa", key=f"del_{s}"):
                db.delete_source(get_db(), s)
                if st.session_state.get("dash_source") == s:
                    st.session_state.pop("dash_source")
                st.rerun()
