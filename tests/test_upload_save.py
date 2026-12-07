"""Kiểm thử trang Tải dữ liệu: file quá 5.000 dòng, chọn trùng cột, đặt tên bộ dữ liệu, ghi đè; trang So sánh
với bộ dữ liệu tải lên. Chạy bằng mô hình giả (MOCK) cho nhanh: chỉ kiểm tra luồng xử lý, không kiểm tra
kết quả mô hình. Ghi vào data/app.db rồi tự xóa bộ thử "__test_save__".

Chạy từ thư mục gốc: python tests/test_upload_save.py
"""
import io
import os
import sys
from pathlib import Path

os.environ["ABSA_MOCK"] = "1"
import pandas as pd  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UP = str(ROOT / "app" / "pages" / "2_Tai_du_lieu.py")
CMP = str(ROOT / "app" / "pages" / "4_So_sanh.py")
sys.path.insert(0, str(ROOT / "src"))
import db  # noqa: E402

NAME = "__test_save__"
failed = []


def check(at, tag, expect_error=None, expect_warning=None, expect_success=None):
    ex = [e.value for e in at.exception]
    errs, warns, succ = [e.value for e in at.error], [w.value for w in at.warning], [s.value for s in at.success]
    ok = not ex
    ok &= expect_error is None or any(expect_error in e for e in errs)
    ok &= expect_warning is None or any(expect_warning in w for w in warns)
    ok &= expect_success is None or any(expect_success in s for s in succ)
    print(f"[{'ĐẠT' if ok else 'LỖI'}] {tag}: exceptions={ex} errors={errs} warnings={[w[:70] for w in warns]} "
          f"success={[s[:60] for s in succ]}")
    if not ok:
        failed.append(tag)


def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")


conn = db.connect()
db.delete_source(conn, NAME)

# 1. File quá 5.000 dòng: cảnh báo và chỉ phân tích 5.000 dòng đầu (không bấm Phân tích)
big = pd.DataFrame({"noi_dung": [f"Pin dùng tốt lần {i}" for i in range(5010)], "so_sao": 5})
at = AppTest.from_file(UP, default_timeout=300).run()
at.file_uploader[0].upload("lon.csv", csv_bytes(big)).run()
check(at, "file 5.010 dòng", expect_warning="chỉ phân tích 5.000 dòng đầu")
print("   ", [m.value for m in at.markdown if "Sẽ phân tích" in m.value])

# 2. File nhỏ có 2 sản phẩm; chọn cùng một cột cho 2 vai trò → cảnh báo
small = pd.DataFrame({
    "Nội dung": ["Pin trâu, dùng cả ngày", "Camera chụp đẹp", "Máy hay nóng khi chơi game",
                 "Giao hàng nhanh, đóng gói kỹ", "Màn hình hơi tối"],
    "Sản phẩm": ["Máy X", "Máy X", "Máy X", "Máy Y", "Máy Y"], "Số sao": [5, 5, 2, 4, 3]})
at = AppTest.from_file(UP, default_timeout=300).run()
at.file_uploader[0].upload("nho.csv", csv_bytes(small)).run()
check(at, "file 5 dòng, đoán cột")
print("    cột đoán:", [(s.label, s.value) for s in at.selectbox])
at.selectbox[1].set_value("Nội dung").run()
check(at, "chọn trùng cột", expect_warning="nhiều vai trò")
at.selectbox[1].set_value("Sản phẩm").run()

# 3. Phân tích (MOCK) rồi lưu với các tên khác nhau
[b for b in at.button if b.label == "Phân tích"][0].click().run()
check(at, "phân tích (MOCK)")
save = lambda: [b for b in at.button if b.label.startswith("Lưu")][0].click().run()  # noqa: E731
at.text_input[0].set_value("").run(); save()
check(at, "tên trống", expect_error="Hãy đặt tên")
at.text_input[0].set_value(db.SAMPLE_SOURCE).run(); save()
check(at, "tên trùng dữ liệu mẫu", expect_error="dành cho dữ liệu mẫu")
at.text_input[0].set_value(NAME).run(); save()
check(at, "lưu tên mới", expect_success="Đã lưu 5 review")
at.run(); save()
check(at, "lưu lại cùng tên, không ghi đè", expect_error="Tên đã tồn tại")
at.checkbox[0].check().run(); save()
check(at, "ghi đè", expect_success="Đã lưu 5 review")
n = db.stats(conn)["sources"].get(NAME)
print(f"    số review của {NAME} sau khi ghi đè: {n} (mong đợi 5, không phải 10)")
if n != 5:
    failed.append("ghi đè: số review")

# 4. So sánh trên bộ vừa lưu (2 sản phẩm, rất ít review → ít dữ liệu, không lỗi)
c = AppTest.from_file(CMP, default_timeout=300)
c.session_state["dash_source"] = NAME
c.run()
check(c, "So sánh bộ tải lên (2 sản phẩm, ít review)")
print("    info:", [i.value[:70] for i in c.info], "| sản phẩm:", [s.value for s in c.selectbox if s.label == "Sản phẩm"])

# 5. Dọn dẹp
print("xóa bộ thử:", db.delete_source(conn, NAME), "| nguồn còn lại:", db.stats(conn)["sources"])
print("KẾT QUẢ:", "ĐẠT" if not failed else f"LỖI ở {failed}")
