import io
import pandas as pd
from streamlit.testing.v1 import AppTest
UP = "D:/do-an/app/pages/2_Tai_du_lieu.py"; DASH = "D:/do-an/app/pages/3_Dashboard.py"

def errs(at, tag):
    ex = [e.value for e in at.exception]
    print(f"[{tag}] exceptions={ex} errors={[e.value for e in at.error]} warnings={[w.value[:70] for w in at.warning]}")

# ---- Tải dữ liệu: file lỗi
at = AppTest.from_file(UP, default_timeout=300).run(); errs(at, "mở trang")
for name, data in [("trong.csv", b""), ("tieu_de.csv", b"a,b\n")]:
    at.file_uploader[0].upload(name, data).run(); errs(at, name)

# ---- Tải dữ liệu: file thật, 30 review + 2 dòng trống + 1 emoji + số sao lỗi
rv = pd.read_csv("data/processed/reviews_analysis.csv", encoding="utf-8-sig")
ph = rv[rv.category == "dien_thoai"].sample(30, random_state=1)
f = pd.DataFrame({"Mã": range(33), "Nội dung": list(ph.content) + ["", "😄😄", None],
                  "Sản phẩm": list(ph.product_name) + ["X", "X", "X"], "Hãng": list(ph.group) + [None, None, None],
                  "Số sao": list(ph.stars.astype(str)) + ["9", "abc", "5"]})
buf = io.BytesIO(); f.to_excel(buf, index=False)
at.file_uploader[0].upload("test_upload.xlsx", buf.getvalue()).run(); errs(at, "xlsx hợp lệ")
print("cột đoán:", [(s.label, s.value) for s in at.selectbox])
print([m.value for m in at.markdown if "Sẽ phân tích" in m.value])
btn = [b for b in at.button if b.label == "Phân tích"][0]; btn.click().run(); errs(at, "phân tích")
print("metrics:", [(m.label, m.value) for m in at.metric]); print("captions:", [c.value for c in at.caption if "review" in c.value][:3])
out = at.dataframe[-1].value; print("bảng kết quả:", out.shape, list(out.columns)[-13:])
print(out[["Nội dung", "Khía cạnh (tóm tắt)", "Chủ đề"]].head(3).to_string())
at.text_input[0].set_value("__test_upload__").run()
[b for b in at.button if b.label.startswith("Lưu")][0].click().run(); errs(at, "lưu"); print([s.value for s in at.success])

# ---- Dashboard: dữ liệu mẫu và bộ vừa lưu
d = AppTest.from_file(DASH, default_timeout=300).run(); errs(d, "dashboard mẫu")
print("nguồn:", d.selectbox[0].value, "| metrics:", [(m.label, m.value) for m in d.metric])
print("subheaders:", [s.value for s in d.subheader]); print("charts:", len(d.get("plotly_chart")))
d.multiselect[0].set_value(["Apple"]).run(); errs(d, "lọc Apple"); print("Apple:", [(m.label, m.value) for m in d.metric])
d.multiselect[2].set_value([1, 2]).run(); errs(d, "Apple 1-2 sao"); print([(m.label, m.value) for m in d.metric])
__import__("sys").path.insert(0, "src"); import db as _db; _pid = int(_db.get_products(_db.connect(), sources=["tgdd_mau"]).query("brand == 'Apple'").sort_values("n_reviews").iloc[-1]["id"]); d.multiselect[1].set_value([_pid]).run(); errs(d, "1 sản phẩm"); print([(m.label, m.value) for m in d.metric])
d.radio[0].set_value("Tỷ lệ trong số lượt nhắc").run(); errs(d, "tỷ lệ %")
d.selectbox[1].set_value("BATTERY").run(); d.radio[1].set_value("positive").run(); errs(d, "review Pin khen")
d.multiselect[0].set_value([]).run(); d.multiselect[1].set_value([]).run(); d.multiselect[2].set_value([]).run()
d.selectbox[0].set_value("__test_upload__").run(); errs(d, "dashboard bộ tải lên"); print([(m.label, m.value) for m in d.metric])
print("caption:", [c.value for c in d.caption][:6])

# ---- Xóa bộ thử
at2 = AppTest.from_file(UP, default_timeout=300).run()
[b for b in at2.button if b.key == "del___test_upload__"][0].click().run(); errs(at2, "xóa")
import sys; sys.path.insert(0, "src"); import db; print("nguồn còn lại:", db.stats(db.connect())["sources"])
