"""Trang chủ. Chạy hệ thống: streamlit run app/Home.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st  # noqa: E402

from common import APP_NAME, db, get_db, page_setup, sidebar_model_info  # noqa: E402

page_setup("Trang chủ")
sidebar_model_info()

st.title(APP_NAME)
st.write("Hệ thống đọc đánh giá của khách hàng bằng tiếng Việt và cho người bán biết khách đang "
         "**khen, chê khía cạnh nào** của sản phẩm và đang **nói về những chủ đề gì**, "
         "thay vì phải đọc từng review.")

st.markdown("""
**Dành cho:** người bán hàng online, thương hiệu nhỏ có nhiều review cần theo dõi.

**Các chức năng**
- **Phân tích nhanh:** nhập một review, xem ngay khía cạnh được nhắc tới và cảm xúc.
- **Tải dữ liệu:** tải lên file CSV/Excel xuất từ trang quản lý shop, phân tích hàng loạt.
- **Dashboard:** tỷ lệ khen/chê theo khía cạnh, phân bố số sao, chủ đề chính, lọc theo hãng và sản phẩm.
- **So sánh:** đặt hai sản phẩm cạnh nhau, xem máy nào được khen hơn ở khía cạnh nào.

10 khía cạnh theo dõi: màn hình, camera, tính năng, pin, hiệu năng, bộ nhớ, thiết kế, giá,
tổng thể, dịch vụ & phụ kiện.
""")

s = db.stats(get_db())
c1, c2, c3 = st.columns(3)
c1.metric("Review trong hệ thống", f"{s['reviews']:,}".replace(",", "."))
c2.metric("Sản phẩm", s["products"])
c3.metric("Lượt nhắc khía cạnh", f"{s['predictions']:,}".replace(",", "."))
st.caption("Dữ liệu mẫu: review điện thoại công khai trên thegioididong.com (thu thập theo robots.txt, "
           "không lưu thông tin người đánh giá). Mô hình: PhoBERT fine-tune trên UIT-ViSFD, BERTopic.")
