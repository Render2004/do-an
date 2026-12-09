"""Kiểm thử cải tiến (d): src/topic_nmf.py (NMF bổ sung vào so sánh mô hình chủ đề).

Chạy: python tests/test_topic_nmf.py   → in "KẾT QUẢ: ĐẠT" nếu mọi ca đều đạt (khoảng 30 giây).
Cần chạy `python src/topic_nmf.py --write` trước (các ca TN-07…TN-10 đọc file nó ghi ra).
Script không huấn luyện lại BERTopic/LDA và không ghi file nào.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"[{'ĐẠT' if ok else 'LỖI'}] {name}" + (f" — {detail}" if detail else ""))


def section(text: str, name: str) -> str | None:
    m = re.search(rf"<!-- {name}_START -->.*?<!-- {name}_END -->", text, re.S)
    return m.group(0) if m else None


# TN-01: import không chạy huấn luyện
t0 = time.perf_counter()
import topic_nmf as tn  # noqa: E402
check("TN-01 Import topic_nmf không huấn luyện gì", time.perf_counter() - t0 < 30,
      f"{time.perf_counter() - t0:.1f} giây")

# TN-02: cùng tập văn bản và cùng cách chấm với topic_model.py
docs, texts, eval_dict, n_all = tn.load_corpus()
check("TN-02 Cùng tập văn bản với BERTopic/LDA", (len(docs), n_all) == (8823, 9111), f"{len(docs)} / {n_all}")
try:
    cv = tn.check_scoring(texts, eval_dict)
    check("TN-03 Chấm lại BERTopic K=10 khớp topic_k_grid.csv", True, f"c_v {cv:.4f}")
except SystemExit as e:
    check("TN-03 Chấm lại BERTopic K=10 khớp topic_k_grid.csv", False, str(e))

# TN-04…TN-06: mô hình trên tập con
sub = docs[:1500]
vec, X = tn.make_tfidf(sub)
vocab = vec.get_feature_names_out()
W1, w1 = tn.fit_nmf(X, vocab, 5)
W2, w2 = tn.fit_nmf(X, vocab, 5)
check("TN-04 NMF K=5: 5 chủ đề × 10 từ khác nhau, đều thuộc từ điển",
      len(w1) == 5 and all(len(set(t)) == 10 and set(t) <= set(vocab) for t in w1) and W1.shape == (1500, 5))
check("TN-05 Chạy lại ra cùng từ khóa (tất định)", w1 == w2 and np.allclose(W1, W2))
_, wkl = tn.fit_nmf(X, vocab, 5, loss="kullback-leibler")
check("TN-06 NMF KL divergence chạy được", len(wkl) == 5 and all(len(t) == 10 for t in wkl))
W = np.array([[0.0, 0.0], [0.2, 0.5], [0.9, 0.1]])
check("TN-07 Review có W toàn 0 không gán chủ đề (-1)", tn.topic_sizes(W).tolist() == [-1, 1, 0])

# TN-08…TN-10: file do --write ghi ra
grid = pd.read_csv(tn.GRID_OUT, encoding="utf-8-sig")
fro = grid[grid["loss"] == "frobenius"]
check("TN-08 topic_nmf_k_grid.csv: 8 K Frobenius + 1 dòng KL",
      sorted(fro["K"]) == sorted(tn.KS) and (grid["loss"] == "kullback-leibler").sum() == 1, f"{len(grid)} dòng")
topics = pd.read_csv(tn.TOPICS_OUT, encoding="utf-8-sig")
check("TN-09 topics_nmf.csv: 10 chủ đề, tổng review không quá 8.823",
      len(topics) == 10 and topics["count"].sum() <= len(docs), f"tổng {topics['count'].sum():,}")
text = (ROOT / "reports" / "results.md").read_text(encoding="utf-8")
block = section(text, "TOPIC_NMF") or ""
r10 = fro[fro["K"] == 10].iloc[0]
check("TN-10 Mục TOPIC_NMF có bảng 3 mô hình, số khớp CSV",
      f"| NMF (Frobenius) | {r10.c_v:.4f} | {r10.npmi:.4f} | {r10.diversity:.3f} |" in block
      and "| BERTopic | 0.6241 | 0.0826 | 0.812 |" in block and tn.FIG_OUT.exists())

# TN-11, TN-12: không làm hỏng dữ liệu đã có
old = subprocess.run(["git", "show", "v1.0-core:reports/results.md"], cwd=ROOT, capture_output=True,
                     encoding="utf-8").stdout
same = [n for n in ("DATA", "TOPIC", "ABSA_SVM", "ABSA_PHOBERT") if section(old, n) == section(text, n)]
check("TN-11 Các mục cũ trong results.md không đổi so với v1.0-core", len(same) == 4, ", ".join(same))
protected = [*(ROOT / "models" / "bertopic").iterdir(), *(ROOT / "models" / "lda").iterdir(),
             ROOT / "data" / "processed" / "topics_bertopic.csv", ROOT / "reports" / "topic_k_grid.csv",
             ROOT / "reports" / "topics_bertopic.csv", ROOT / "reports" / "figures" / "topic_coherence_k.png"]
newest = max(p.stat().st_mtime for p in protected)
tracked_clean = subprocess.run(
    ["git", "diff", "--quiet", "v1.0-core", "--", "reports/topic_k_grid.csv", "reports/topics_bertopic.csv",
     "reports/topics_lda.csv", "reports/topic_eval.csv", "reports/figures/topic_coherence_k.png"], cwd=ROOT).returncode == 0
check("TN-12 Mô hình và file BERTopic/LDA không bị ghi đè",
      newest < tn.GRID_OUT.stat().st_mtime and tracked_clean,
      f"{len(protected)} file, sửa lần cuối trước khi chạy NMF; file theo dõi bằng git khớp v1.0-core")

failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)}/{len(results)} ca đạt")
print("KẾT QUẢ: ĐẠT" if not failed else "KẾT QUẢ: KHÔNG ĐẠT")
sys.exit(1 if failed else 0)
