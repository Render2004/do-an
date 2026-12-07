import sys, time
sys.path.insert(0, "src")
import numpy as np, pandas as pd
from inference import ReviewAnalyzer
an = ReviewAnalyzer()
rv = pd.read_csv("data/processed/reviews_analysis.csv", encoding="utf-8-sig")
phone = rv[rv.category == "dien_thoai"].head(400).reset_index(drop=True)
t = time.perf_counter(); calls = []
df = an.analyze_batch(phone.content, progress=lambda d, n: calls.append(d))
print(f"analyze_batch 400 review: {time.perf_counter()-t:.1f} giây, progress {calls}")
pr = pd.read_csv("data/processed/predictions_absa.csv", encoding="utf-8-sig").set_index("review_id").loc[phone.review_id]
print("ABSA khớp predictions_absa.csv:", f"{(df[an.aspects].values == pr[an.aspects].values).all(axis=1).mean():.1%}")
tp = pd.read_csv("data/processed/topics_bertopic.csv", encoding="utf-8-sig").set_index("review_id").loc[phone.review_id]
print("Chủ đề khớp topics_bertopic.csv:", f"{(df.topic_id.values == tp.topic_id.values).mean():.1%}",
      "| -1 khớp:", ((df.topic_id.values == -1) == (tp.topic_id.values == -1)).all())
# analyze() và analyze_batch() phải cho cùng kết quả
r = an.analyze(phone.content[5]); print("analyze == batch:", r["labels"] == df.loc[5, an.aspects].tolist(), r["topic_id"] == df.topic_id[5])
# Ca biên
long = " ".join(["Pin dùng được hai ngày, camera chụp đẹp, màn hình sáng rõ."] * 40)
e = an.analyze_batch([None, float("nan"), "", "😄", "ok", long])
print(e[["aspects_vi", "topic_id", "n_tokens", "truncated", "is_empty"]].to_string())
print("batch rỗng:", an.analyze_batch([]).shape)
print(df.columns.tolist())
