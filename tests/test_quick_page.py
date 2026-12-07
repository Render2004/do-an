import sys, warnings
from streamlit.testing.v1 import AppTest

page = "D:/do-an/app/pages/1_Phan_tich_nhanh.py"
def show(at, tag):
    print(f"\n=== {tag} ===")
    for e in at.exception: print("EXCEPTION:", e.value)
    for w in at.warning: print("warning:", w.value)
    for i in at.info: print("info:", i.value[:80])
    for s in at.subheader: print("subheader:", s.value)
    for m in at.markdown:
        v = m.value
        if "độ tin cậy" in v:
            import re; print("cards:", re.findall(r'600">([^<]+)</div><div[^>]*>([^<]+)</div><div[^>]*>([^<]+)', v))
        elif v.startswith("**"): print("md:", v)
    for c in at.caption: print("caption:", c.value[:110])

at = AppTest.from_file(page, default_timeout=300).run()
show(at, "mở trang")
at.button[0].click().run(); print("text sau khi bấm ví dụ:", at.text_area[0].value[:50])
at.button[-1].click().run(); show(at, "ví dụ 1")
at.text_area[0].input("   ").run(); at.button[-1].click().run(); show(at, "chỉ khoảng trắng")
at.text_area[0].input("😄😄😄").run(); at.button[-1].click().run(); show(at, "chỉ emoji")
at.text_area[0].input("ok").run(); at.button[-1].click().run(); show(at, "ok")
at.text_area[0].input("Mình mua hôm qua.").run(); at.button[-1].click().run(); show(at, "không khía cạnh")
at.text_area[0].input(" ".join(["Pin dùng được hai ngày, camera chụp đẹp, màn hình sáng."] * 40)).run(); at.button[-1].click().run(); show(at, "rất dài")

h = AppTest.from_file("D:/do-an/app/Home.py", default_timeout=300).run()
print("\n=== Home ==="); [print("EXCEPTION:", e.value) for e in h.exception]; print([(m.label, m.value) for m in h.metric])
