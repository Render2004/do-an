"""Kiểm thử trang So sánh (và Dashboard sau khi chuyển hàm review tiêu biểu sang common.py) bằng AppTest.

Chạy từ thư mục gốc: python tests/test_compare_page.py
"""
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
CMP = str(ROOT / "app" / "pages" / "4_So_sanh.py")
DASH = str(ROOT / "app" / "pages" / "3_Dashboard.py")
sys.path.insert(0, str(ROOT / "src"))
import db  # noqa: E402

failed = []


def check(at, tag):
    ex = [e.value for e in at.exception]
    print(f"[{tag}] exceptions={ex} warnings={[w.value[:80] for w in at.warning]} "
          f"info={[i.value[:80] for i in at.info]}")
    if ex:
        failed.append(tag)


def summary(at):
    return [m.value for m in at.markdown if "khen nhiều hơn" in m.value or "Tương đương" in m.value]


at = AppTest.from_file(CMP, default_timeout=300).run()
check(at, "mở trang (mặc định 2 máy nhiều review nhất)")
print("selectbox:", [(s.label, s.value) for s in at.selectbox])
print("metrics:", [(m.label, m.value) for m in at.metric])
print("tóm tắt:", summary(at))
print("caption:", [c.value for c in at.caption if "Tỷ lệ khen" in c.value])
print("số biểu đồ:", len(at.get("plotly_chart")), "| bảng:", at.dataframe[0].value.shape if at.dataframe else None)
print(at.dataframe[0].value.to_string() if at.dataframe else "")

# Chọn cùng một máy cho hai bên → cảnh báo, không lỗi
prod_a = [s for s in at.selectbox if s.label == "Sản phẩm"][0]
prod_b = [s for s in at.selectbox if s.label == "Sản phẩm"][1]
prod_b.set_value(prod_a.value).run()
check(at, "trùng sản phẩm")
assert at.warning, "phải có cảnh báo khi chọn trùng"

# Lọc hãng ở máy B: Samsung
at = AppTest.from_file(CMP, default_timeout=300).run()
[s for s in at.selectbox if s.label == "Hãng"][1].set_value("Samsung").run()
check(at, "máy B = Samsung")
print("máy B:", [s.value for s in at.selectbox if s.label == "Sản phẩm"], "tóm tắt:", summary(at))

# Đổi khía cạnh, cảm xúc ở review tiêu biểu
asp = [s for s in at.selectbox if s.label == "Khía cạnh"][0]
asp.set_value("BATTERY").run()
check(at, "review: Pin")
seg = at.get("button_group")[0]
seg.set_value("positive").run()
check(at, "review: Pin khen")
print("caption review:", [c.value for c in at.caption if "lượt khen" in c.value])

# Hai máy ít review → ít dữ liệu
conn = db.connect()
p = db.get_products(conn, sources=[db.SAMPLE_SOURCE]).sort_values("n_reviews")
small = p[p["n_reviews"] <= 3]["id"].tolist()[:2]
at = AppTest.from_file(CMP, default_timeout=300).run()
sel = [s for s in at.selectbox if s.label == "Sản phẩm"]
sel[0].set_value(small[0]).run()
[s for s in at.selectbox if s.label == "Sản phẩm"][1].set_value(small[1]).run()
check(at, f"2 máy ít review {small}")
print("biểu đồ:", len(at.get("plotly_chart")), "caption:", [c.value for c in at.caption if "Ít dữ liệu" in c.value])

# Dashboard vẫn chạy sau khi dùng hàm chung
d = AppTest.from_file(DASH, default_timeout=300).run()
check(d, "dashboard")
print("dashboard subheaders:", [s.value for s in d.subheader], "| quote:", sum(m.value.startswith(">") for m in d.markdown))

print("KẾT QUẢ:", "ĐẠT" if not failed else f"LỖI ở {failed}")
