import json, sys
from pathlib import Path
sys.path.insert(0, "D:/do-an/app")
import plotly.io as pio
from streamlit.testing.v1 import AppTest
import common
out = Path(sys.argv[1]); mode = sys.argv[2]
if mode == "dark":
    common.CHART_COLORS["light"] = common.CHART_COLORS["dark"]
bg = common.CHART_COLORS["dark" if mode == "dark" else "light"]["surface"]
d = AppTest.from_file("D:/do-an/app/pages/3_Dashboard.py", default_timeout=300).run()
assert not d.exception, d.exception
if len(sys.argv) > 3:
    d.radio[0].set_value("Tỷ lệ trong số lượt nhắc").run()
for i, ch in enumerate(d.get("plotly_chart")):
    fig = pio.from_json(ch.proto.spec)
    html = pio.to_html(fig, include_plotlyjs=True, full_html=True, config={"staticPlot": True})
    html = html.replace("<body>", f'<body style="margin:0;background:{bg};width:900px">')
    (out / f"chart_{mode}{'_pct' if len(sys.argv) > 3 else ''}_{i}.html").write_text(html, encoding="utf-8")
print("ok", len(d.get("plotly_chart")))
