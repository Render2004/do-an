"""Trang chủ. Chạy hệ thống: streamlit run app/Home.py

Trang này không nạp mô hình (không gọi get_analyzer()): ví dụ kết quả là kết quả thật của
PhoBERT đã lưu sẵn, số liệu lấy từ CSDL, độ chính xác lấy từ reports/results.md.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

from common import (APP_NAME, ASPECT_VI, ASPECTS, aspect_cards_html, db, fmt_int, get_db,  # noqa: E402
                    model_version_light, page_setup, sidebar_model_info)

# Đường dẫn trang con, tính từ app/Home.py (thư mục pages/ của Streamlit)
PAGE_QUICK = "pages/1_Phan_tich_nhanh.py"
PAGE_UPLOAD = "pages/2_Tai_du_lieu.py"
PAGE_DASHBOARD = "pages/3_Dashboard.py"
PAGE_COMPARE = "pages/4_So_sanh.py"

# Ví dụ kết quả: chạy PhoBERT (phobert-absa-20261207-ep9) + BERTopic một lần cho câu dưới đây
# ngày 9/12/2026 rồi lưu lại, để Trang chủ không phải nạp mô hình.
EXAMPLE_TEXT = ("Máy chạy mượt, pin dùng được cả ngày nhưng camera chụp tối hơi mờ. "
                "Nhân viên tư vấn nhiệt tình.")
EXAMPLE_ASPECTS = [
    {"aspect_vi": "Camera", "sentiment": "negative", "confidence": 0.677},
    {"aspect_vi": "Pin", "sentiment": "positive", "confidence": 0.792},
    {"aspect_vi": "Hiệu năng", "sentiment": "positive", "confidence": 0.853},
    {"aspect_vi": "Dịch vụ & phụ kiện", "sentiment": "positive", "confidence": 0.882},
]
EXAMPLE_TOPIC = "Trải nghiệm máy: mượt, camera"

# Kết quả trên tập test UIT-ViSFD (2.224 câu), xem reports/results.md (ABSA_SVM, ABSA_PHOBERT)
PHOBERT_MACRO_F1 = "0,643"
PHOBERT_DETECT_F1 = "0,908"
PHOBERT_SENT_F1 = "0,816"
SVM_MACRO_F1 = "0,620"

page_setup("Trang chủ")
sidebar_model_info()

# ----------------------------------------------------------------------
# Mở đầu
# ----------------------------------------------------------------------
st.title(APP_NAME)
st.markdown("Hệ thống đọc đánh giá của khách hàng bằng tiếng Việt và cho người bán biết khách đang "
            "**khen, chê khía cạnh nào** của sản phẩm và đang **nói về những chủ đề gì**, "
            "thay vì phải đọc từng review.")
with st.container(horizontal=True):
    st.page_link(PAGE_QUICK, label="Thử phân tích một review", icon=":material/edit_note:")
    st.page_link(PAGE_DASHBOARD, label="Xem Dashboard dữ liệu mẫu", icon=":material/bar_chart:")

# ----------------------------------------------------------------------
# Vấn đề và cách giải quyết
# ----------------------------------------------------------------------
problem, solution = st.columns(2, border=True)
with problem:
    st.subheader("Vấn đề", icon=":material/help:")
    st.markdown(
        "- Mỗi sản phẩm có hàng trăm review, người bán **không đọc xuể**.\n"
        "- Số sao trung bình không nói khách chê **điều gì**: pin, camera hay giao hàng.\n"
        "- Lời chê lặp lại bị bỏ sót cho tới khi thành đánh giá 1 sao hàng loạt.")
with solution:
    st.subheader("Hệ thống làm gì", icon=":material/lightbulb:")
    st.markdown(
        "- Nhận ra **10 khía cạnh** trong từng review và cho biết khách khen hay chê.\n"
        "- Gom review thành **chủ đề** kèm từ khóa để thấy khách đang bàn về điều gì.\n"
        "- Tổng hợp theo hãng, sản phẩm; chỉ ra **vấn đề cần chú ý** và so sánh hai sản phẩm.")

# ----------------------------------------------------------------------
# Ví dụ kết quả (tĩnh)
# ----------------------------------------------------------------------
st.subheader("Ví dụ kết quả", icon=":material/visibility:")
with st.container(border=True):
    st.markdown(f"> {EXAMPLE_TEXT}")
    st.html(aspect_cards_html(EXAMPLE_ASPECTS))
    st.markdown(f"**Chủ đề:** {EXAMPLE_TOPIC}")
    st.caption("Kết quả thật của mô hình cho câu trên, lưu sẵn để trang chủ mở nhanh. "
               "Thử với review của bạn ở trang Phân tích nhanh.")

# ----------------------------------------------------------------------
# Cách dùng 3 bước
# ----------------------------------------------------------------------
st.subheader("Cách dùng", icon=":material/route:")
steps = [
    (":material/download:", "1. Xuất review",
     "Xuất review từ trang quản lý shop ra file CSV hoặc Excel (dòng đầu là tên cột).", None, None),
    (":material/upload_file:", "2. Tải lên và phân tích",
     "Chọn cột nội dung (và cột sản phẩm, số sao nếu có), bấm Phân tích, tải kết quả về.",
     PAGE_UPLOAD, "Mở trang Tải dữ liệu"),
    (":material/insights:", "3. Xem kết quả",
     "Xem tỷ lệ khen/chê theo khía cạnh, chủ đề chính, vấn đề cần chú ý; so sánh hai sản phẩm.",
     PAGE_DASHBOARD, "Mở Dashboard"),
]
for col, (icon, title, body, page, link_label) in zip(st.columns(3), steps):
    with col.container(border=True, height="stretch"):
        st.markdown(f"**{icon} {title}**")
        st.markdown(body)
        if page:
            st.space("stretch")
            st.page_link(page, label=link_label, icon=":material/arrow_forward:")

# ----------------------------------------------------------------------
# Các chức năng
# ----------------------------------------------------------------------
st.subheader("Các chức năng", icon=":material/apps:")
features = [
    (PAGE_QUICK, ":material/edit_note:", "Phân tích nhanh",
     "Nhập một review, xem ngay khía cạnh được nhắc tới, khen hay chê và chủ đề."),
    (PAGE_UPLOAD, ":material/upload_file:", "Tải dữ liệu",
     "Tải lên file CSV/Excel (tối đa 5.000 dòng), phân tích hàng loạt, tải kết quả về."),
    (PAGE_DASHBOARD, ":material/bar_chart:", "Dashboard",
     "Khen/chê theo khía cạnh, phân bố số sao, chủ đề chính, vấn đề cần chú ý; lọc theo hãng, sản phẩm."),
    (PAGE_COMPARE, ":material/compare_arrows:", "So sánh",
     "Đặt hai sản phẩm cạnh nhau, xem máy nào được khen nhiều hơn ở khía cạnh nào."),
]
with st.grid(4, min_column_width=220):
    for page, icon, title, body in features:
        with st.container(border=True, height="stretch"):
            st.page_link(page, label=f"**{title}**", icon=icon)
            st.caption(body)

# ----------------------------------------------------------------------
# Số liệu trong hệ thống (từ CSDL)
# ----------------------------------------------------------------------
st.subheader("Dữ liệu trong hệ thống", icon=":material/database:")
s = db.stats(get_db())
c1, c2, c3 = st.columns(3)
c1.metric("Review trong hệ thống", fmt_int(s["reviews"]), border=True)
c2.metric("Sản phẩm", fmt_int(s["products"]), border=True)
c3.metric("Lượt nhắc khía cạnh", fmt_int(s["predictions"]), border=True)
st.caption("Dữ liệu mẫu: review điện thoại công khai trên thegioididong.com (thu thập theo robots.txt, "
           "không lưu thông tin người đánh giá). Dữ liệu bạn tải lên được cộng vào các số trên.")

# ----------------------------------------------------------------------
# Về mô hình
# ----------------------------------------------------------------------
with st.expander("Về mô hình", icon=":material/model_training:"):
    st.markdown(
        f"- **Khen/chê theo khía cạnh:** PhoBERT fine-tune trên UIT-ViSFD (11.122 bình luận điện thoại "
        f"có nhãn), phiên bản `{model_version_light()}`.\n"
        f"- **Độ chính xác trên tập test** (2.224 câu): Macro-F1 4 lớp **{PHOBERT_MACRO_F1}** "
        f"(mô hình đối chứng TF-IDF + SVM: {SVM_MACRO_F1}); F1 phát hiện khía cạnh {PHOBERT_DETECT_F1}; "
        f"F1 cảm xúc {PHOBERT_SENT_F1}.\n"
        "- **Chủ đề:** BERTopic, 10 chủ đề, huấn luyện trên 8.823 review điện thoại, laptop, "
        "phụ kiện đã làm sạch.\n"
        f"- **10 khía cạnh:** {', '.join(ASPECT_VI[a] for a in ASPECTS)}.")
    st.caption("Mô hình còn hạn chế: hiếm khi nhận ra khía cạnh Bộ nhớ, và đôi khi đọc nhầm lời chê nhẹ "
               "về giá (ví dụ \"giá hơi cao\") thành khen. Độ tin cậy dưới 60% được ghi \"chưa chắc\".")
