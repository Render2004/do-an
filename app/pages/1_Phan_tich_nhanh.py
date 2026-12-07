"""Trang Phân tích nhanh: nhập một review → khía cạnh, khen/chê từng khía cạnh, chủ đề."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from common import (NO_ASPECT_TEXT, aspect_cards_html, get_analyzer, topic_table,  # noqa: E402
                    legend_html, page_setup, sidebar_model_info)

page_setup("Phân tích nhanh")
sidebar_model_info()

EXAMPLES = {
    "Khen và chê": "Pin trâu, dùng cả ngày không hết, nhưng camera chụp đêm hơi mờ. Giá hơi cao so với cấu hình.",
    "Dịch vụ": "Nhân viên tư vấn nhiệt tình, giao hàng nhanh, đóng gói cẩn thận.",
    "Lỗi máy": "Máy mới mua 1 tuần đã bị đơ, chơi game nóng ran, sạc rất lâu đầy.",
    "Teencode": "sp dc, mh đẹp, chơi lq ko lag, bh nhanh 👍👍",
}
MAX_CHARS = 5000


def set_example(text: str) -> None:
    st.session_state.qa_text = text
    st.session_state.pop("qa_result", None)


st.title("Phân tích nhanh")
st.write("Dán một đánh giá của khách. Hệ thống cho biết khách đang **khen hay chê khía cạnh nào** "
         "của sản phẩm (pin, camera, giá, dịch vụ…) và review thuộc **chủ đề** nào.")

st.caption("Thử nhanh với ví dụ:")
cols = st.columns(len(EXAMPLES))
for col, (label, text) in zip(cols, EXAMPLES.items()):
    col.button(label, on_click=set_example, args=(text,), width="stretch")

text = st.text_area("Nội dung review", key="qa_text", height=130, max_chars=MAX_CHARS,
                    placeholder="Ví dụ: Màn hình đẹp, pin trâu nhưng loa hơi nhỏ…")

if st.button("Phân tích", type="primary"):
    if not text or not text.strip():
        st.session_state.pop("qa_result", None)
        st.warning("Hãy nhập nội dung review trước khi phân tích.")
    else:
        analyzer = get_analyzer()
        start = time.perf_counter()
        result = analyzer.analyze(text)
        result["elapsed_ms"] = (time.perf_counter() - start) * 1000
        st.session_state.qa_result = result

r = st.session_state.get("qa_result")
if r:
    st.divider()
    if r["is_empty"]:
        st.warning("Review không còn chữ nào sau khi bỏ emoji, ký hiệu và đường dẫn, nên không phân tích được.")
    else:
        # ---- Khía cạnh
        n = {s: sum(a["sentiment"] == s for a in r["aspects"]) for s in ("positive", "negative", "neutral")}
        st.subheader("Khía cạnh được nhắc tới")
        if r["no_aspect"]:
            st.info(f"{NO_ASPECT_TEXT}. Review có thể chỉ là nhận xét chung chung, hỏi đáp, "
                    "hoặc nói về điều nằm ngoài 10 khía cạnh hệ thống theo dõi.")
        else:
            st.markdown(aspect_cards_html(r["aspects"]), unsafe_allow_html=True)
            st.markdown(legend_html(), unsafe_allow_html=True)
            st.caption(f"{len(r['aspects'])} khía cạnh: {n['positive']} khen, {n['negative']} chê, "
                       f"{n['neutral']} trung tính.")

        # ---- Chủ đề
        st.subheader("Chủ đề")
        if r["topic_id"] < 0:
            st.write("Review quá ngắn để xác định chủ đề.")
        else:
            st.markdown(f"**{r['topic_name']}**")
            kw = topic_table().set_index("topic_id")["keywords"].get(r["topic_id"])
            if kw:
                st.caption(f"Từ khóa của chủ đề: {kw}")

        if r["truncated"]:
            st.caption(f"Review dài ({r['n_tokens']} token), mô hình chỉ đọc 256 token đầu.")

    # ---- Chi tiết kỹ thuật
    with st.expander("Chi tiết kỹ thuật"):
        an = get_analyzer()
        st.markdown("**Văn bản sau tiền xử lý** (chuẩn hóa, sửa teencode, tách từ):")
        st.code(r["text_seg"] or "(rỗng)", language=None)
        st.dataframe(pd.DataFrame({
            "Khía cạnh": [an.aspect_vi[a] for a in an.aspects],
            "Nhãn": [an.class_vi[c] for c in r["labels"]],
            "Lớp": r["labels"],
        }), hide_index=True, width="stretch")
        st.caption(f"Mô hình `{r['model_version']}` · thời gian {r['elapsed_ms']:.0f} ms trên CPU")
