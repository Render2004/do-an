import sys; sys.path.insert(0, "src")
from pathlib import Path
import pandas as pd
import db
from inference import ReviewAnalyzer
p = Path(sys.argv[1]); p.unlink(missing_ok=True)
c = db.connect(p); db.load_sample(c)
an = ReviewAnalyzer(mock=True)
up = pd.DataFrame({"content": ["Pin yếu quá", "Shop giao nhanh", None],
                   "product_name": ["Máy A", "Máy A", "Máy B"], "stars": [2, 5, 9]})   # không có brand, sao 9 không hợp lệ
print("lưu:", db.save_reviews(c, up, an.analyze_batch(up.content), "upload.csv"))
print("lưu lần 2:", db.save_reviews(c, up, an.analyze_batch(up.content), "upload.csv"))
print("không có cột sản phẩm:", db.save_reviews(c, pd.DataFrame({"content": ["ok lắm"]}), an.analyze_batch(["ok lắm"]), "x.csv"))
print(db.stats(c))
print(db.get_products(c, sources=["upload.csv"]).to_string())
print(db.get_reviews(c, sources=["upload.csv", "x.csv"])[["review_id","content","stars","product_name","topic_id"]].to_string())
r = db.get_reviews(c, brands=["Apple"], stars=[1]); print("Apple 1 sao:", len(r))
print(db.aspect_summary(c, brands=["Samsung"]).head(3).to_string())
print("xóa:", db.delete_source(c, "upload.csv"), db.stats(c))
