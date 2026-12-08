"""Kiểm thử Trang chủ (cải tiến c) bằng Streamlit AppTest.

Chạy: python tests/test_home_page.py   → in "KẾT QUẢ: ĐẠT" nếu mọi ca đều đạt.

Phần 1 (mô hình thật): trang không lỗi, KHÔNG nạp mô hình (ReviewAnalyzer bị thay bằng hàm báo lỗi),
3 chỉ số khớp CSDL, ví dụ tĩnh có thẻ Khen/Chê, các page_link trỏ đúng trang có thật.
Phần 2 (ABSA_MOCK=1): trang chạy, thanh bên có cảnh báo MOCK; bấm sang từng trang được liên kết không lỗi.
"""
import os
import sys
import time
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "app"))

from streamlit.testing.v1 import AppTest  # noqa: E402

import db  # noqa: E402
import inference  # noqa: E402

HOME = str(ROOT / "app" / "Home.py")
PAGE_FILES = {  # tên trang (theo tên file) → đường dẫn tương đối với Home.py
    "Phan_tich_nhanh": "pages/1_Phan_tich_nhanh.py",
    "Tai_du_lieu": "pages/2_Tai_du_lieu.py",
    "Dashboard": "pages/3_Dashboard.py",
    "So_sanh": "pages/4_So_sanh.py",
}
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"[{'ĐẠT' if ok else 'LỖI'}] {name}" + (f" — {detail}" if detail else ""))


def fmt_int(n) -> str:
    return f"{int(n):,}".replace(",", ".")


# ----------------------------------------------------------------------
# Phần 1: mô hình thật, Trang chủ không được nạp mô hình
# ----------------------------------------------------------------------
os.environ.pop("ABSA_MOCK", None)


def _no_model(*args, **kwargs):
    raise RuntimeError("Trang chủ không được nạp mô hình")


with patch.object(inference.ReviewAnalyzer, "__init__", _no_model):
    t0 = time.perf_counter()
    h = AppTest.from_file(HOME, default_timeout=120).run()
    elapsed = time.perf_counter() - t0

check("TC-01 Trang chủ chạy không lỗi", not h.exception, "; ".join(e.value for e in h.exception))
check("TC-02 Không nạp mô hình (không gọi ReviewAnalyzer)",
      not any("không được nạp mô hình" in e.value for e in h.exception), f"{elapsed:.1f} giây")

s = db.stats(db.connect())
metrics = {m.label: m.value for m in h.metric}
expected = {"Review trong hệ thống": fmt_int(s["reviews"]), "Sản phẩm": fmt_int(s["products"]),
            "Lượt nhắc khía cạnh": fmt_int(s["predictions"])}
check("TC-03 Ba chỉ số khớp CSDL", metrics == expected, str(metrics))

cards = h.html[0].value if h.html else ""
check("TC-04 Ví dụ tĩnh có thẻ Khen và Chê", "Khen" in cards and "Chê" in cards and "Camera" in cards)

links = [(p.value, p.proto.page, p.proto.page_script_hash) for p in h.page_link]
check("TC-05 Mọi page_link trỏ tới trang có thật",
      bool(links) and all(page in PAGE_FILES and hash_ for _, page, hash_ in links),
      f"{len(links)} liên kết")
check("TC-06 Có liên kết tới đủ 4 trang", {page for _, page, _ in links} == set(PAGE_FILES),
      ", ".join(sorted({page for _, page, _ in links})))

subheaders = [x.value for x in h.subheader]
check("TC-07 Đủ các mục chính",
      all(x in subheaders for x in ("Vấn đề", "Ví dụ kết quả", "Cách dùng", "Các chức năng",
                                    "Dữ liệu trong hệ thống")), str(subheaders))
model_md = " ".join(m.value for m in h.expander[0].markdown) if h.expander else ""
check("TC-08 Mục Về mô hình có số liệu và 10 khía cạnh",
      "0,643" in model_md and "0,620" in model_md and "Dịch vụ & phụ kiện" in model_md and "Bộ nhớ" in model_md)
check("TC-09 Thanh bên không có cảnh báo MOCK khi chạy mô hình thật", not h.sidebar.warning)

# ----------------------------------------------------------------------
# Phần 2: chế độ MOCK, đi theo từng liên kết
# ----------------------------------------------------------------------
os.environ["ABSA_MOCK"] = "1"
m = AppTest.from_file(HOME, default_timeout=120).run()
check("TC-10 MOCK: Trang chủ chạy không lỗi", not m.exception, "; ".join(e.value for e in m.exception))
check("TC-11 MOCK: thanh bên có cảnh báo mô hình giả",
      any("MOCK" in w.value for w in m.sidebar.warning))
for page, path in PAGE_FILES.items():
    at = AppTest.from_file(HOME, default_timeout=300).run()
    at.switch_page(path).run()
    check(f"TC-12 MOCK: mở trang {page} từ Trang chủ", not at.exception,
          "; ".join(e.value for e in at.exception))
os.environ.pop("ABSA_MOCK", None)

failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)}/{len(results)} ca đạt")
print("KẾT QUẢ: ĐẠT" if not failed else "KẾT QUẢ: KHÔNG ĐẠT")
sys.exit(1 if failed else 0)
