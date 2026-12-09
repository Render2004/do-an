"""
topic_nmf.py — Cải tiến (d): NMF bổ sung vào so sánh mô hình chủ đề (BERTopic, LDA, NMF).

Cách chạy:
    python src/topic_nmf.py            # quét K cho NMF, in kết quả (không ghi file)
    python src/topic_nmf.py --write    # ghi thêm reports/topic_nmf_k_grid.csv, reports/topics_nmf.csv,
                                       # reports/figures/topic_coherence_k_3models.png và mục TOPIC_NMF
                                       # trong reports/results.md

KHÔNG huấn luyện lại BERTopic/LDA và KHÔNG ghi đè file của chúng: số liệu BERTopic, LDA đọc từ
reports/topic_k_grid.csv (do src/topic_model.py tạo trước đó). NMF không đưa vào ứng dụng.

Để số liệu so sánh được với BERTopic/LDA, dùng đúng cách chấm của src/topic_model.py:
cùng 8.823 review (còn >= MIN_TOKENS từ sau khi bỏ stopword), cùng cột text_topic, cùng gensim
Dictionary đầy đủ để tính coherence, top 10 từ mỗi chủ đề, cùng dải K (KS).
Script tự kiểm tra cách chấm: chấm lại từ khóa BERTopic K = 10 (reports/topics_bertopic.csv)
phải ra đúng số đã ghi trong topic_k_grid.csv.

Cấu hình NMF (scikit-learn): TF-IDF trên text_topic (đã tách từ → tách theo dấu cách), bỏ từ có
mặt ở < 5 review hoặc > 50% review (giống bộ lọc từ điển của LDA); init="nndsvda" (tất định),
random_state=42. Mất mát chính: Frobenius, quét cả dải K. Thêm một dòng KL divergence ở K = 10
(solver "mu") để tham khảo.
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import write_results_section  # noqa: E402
from preprocess import PREPROCESS_VERSION  # noqa: E402
from topic_model import (DEFAULT_K, FIGURES, INK, INK_2, KS, MIN_TOKENS, REPORTS, SEED,  # noqa: E402
                         TOP_N, BLUE, ORANGE, _style_axes, load_docs, score_row)

AQUA = "#00b894"  # slot 3 của bảng màu phân loại (dataviz), sau xanh dương (BERTopic) và cam (LDA)
MIN_DF, MAX_DF = 5, 0.5
MAX_ITER = 1000
GRID_OUT = REPORTS / "topic_nmf_k_grid.csv"
TOPICS_OUT = REPORTS / "topics_nmf.csv"
FIG_OUT = FIGURES / "topic_coherence_k_3models.png"

# Nhận xét định tính cho results.md: viết tay sau khi đọc từ khóa của lần chạy 10/12/2026
# (NMF với nndsvda là tất định, chạy lại ra cùng từ khóa). Đổi cấu hình thì đọc lại và sửa.
INTERPRETATION = """\
**Nhận xét.** Ở cùng K = 10, BERTopic vẫn cao nhất ở cả ba độ đo (c_v 0,624; NPMI 0,083; diversity 0,812). \
NMF (Frobenius) đứng thứ hai về c_v (0,593) và NPMI (0,080), gần BERTopic hơn LDA nhiều về NPMI (LDA 0,039), \
nhưng diversity thấp nhất (0,750): các từ chung như "âm_thanh", "sài", "hàng", "về" lặp lại ở nhiều chủ đề. \
NMF với KL divergence đổi lại diversity cao nhất (0,900), c_v 0,606 nhưng NPMI giảm (0,066). \
Giống LDA, NMF đạt c_v và NPMI cao nhất ở K = 5 (c_v 0,644, cao hơn mọi mô hình ở mọi K trong dải quét), \
và cả ba độ đo giảm dần khi K tăng (diversity còn 0,600 ở K = 30). Như đã nói ở mục trên, 5 chủ đề quá thô \
cho người bán, nên so sánh chính đặt ở K = 10.

Về từ khóa ở K = 10: NMF tách rõ các nhóm tai nghe (2), nhân viên/phục vụ (4), pin (7), sạc/cáp (1), \
bảo hành/đổi trả (3), và có riêng một chủ đề giá (9: "giá, tầm, rẻ, tiền"), điều BERTopic gộp vào \
"Đánh giá chung: chất lượng, giá". Điểm yếu: chủ đề 0 trộn lời khen chung với "cáp", "âm_thanh"; chủ đề 6 chỉ gồm \
từ chỉ thời gian sử dụng ("dùng, thấy, tháng, hiện_tại"); chủ đề 8 gộp khen máy ("đẹp, mượt") với lỗi máy \
("nóng, lỗi, đơ"), trong khi BERTopic tách thành "Trải nghiệm máy" và "Lỗi máy"; và không có chủ đề âm thanh riêng. \
NMF rất nhanh (huấn luyện dưới 2 giây mỗi K trên CPU, không cần mô hình embedding), nên là đối chứng mạnh và rẻ; \
hệ thống vẫn dùng BERTopic K = 10. NMF không đưa vào ứng dụng."""


# ---------------------------------------------------------------------------
# Dữ liệu và mô hình
# ---------------------------------------------------------------------------
def load_corpus():
    """(docs, texts, eval_dict, n_all): đúng tập văn bản và dictionary mà topic_model.py dùng."""
    from gensim.corpora import Dictionary

    df_all = load_docs()
    df = df_all[df_all["n_topic_tokens"] >= MIN_TOKENS].reset_index(drop=True)
    docs = df["text_topic"].tolist()
    texts = [d.split() for d in docs]
    return docs, texts, Dictionary(texts), len(df_all)


def make_tfidf(docs: list[str], min_df=MIN_DF, max_df=MAX_DF):
    from sklearn.feature_extraction.text import TfidfVectorizer

    vec = TfidfVectorizer(tokenizer=str.split, token_pattern=None, lowercase=False,
                          preprocessor=None, min_df=min_df, max_df=max_df)
    return vec, vec.fit_transform(docs)


def fit_nmf(X, vocab: np.ndarray, k: int, loss: str = "frobenius"):
    """Trả (W, danh sách top-N từ của từng chủ đề)."""
    from sklearn.decomposition import NMF

    if loss == "frobenius":
        model = NMF(n_components=k, init="nndsvda", random_state=SEED, max_iter=MAX_ITER)
    else:
        model = NMF(n_components=k, init="nndsvda", random_state=SEED, max_iter=MAX_ITER,
                    solver="mu", beta_loss="kullback-leibler")
    W = model.fit_transform(X)
    words = [vocab[np.argsort(-row)[:TOP_N]].tolist() for row in model.components_]
    return W, words


def topic_sizes(W: np.ndarray) -> np.ndarray:
    """Chủ đề của mỗi review = trọng số lớn nhất; review có W toàn 0 → -1 (không gán)."""
    assign = W.argmax(axis=1)
    assign[W.max(axis=1) <= 0] = -1
    return assign


def check_scoring(texts, eval_dict) -> float:
    """Chấm lại từ khóa BERTopic K = 10 đã lưu; phải khớp topic_k_grid.csv (cùng cách chấm)."""
    words = pd.read_csv(REPORTS / "topics_bertopic.csv", encoding="utf-8-sig")
    words = words.sort_values("topic_id")["top_words"].str.split(", ").tolist()
    got = score_row("BERTopic", len(words), words, texts, eval_dict)["c_v"]
    grid = pd.read_csv(REPORTS / "topic_k_grid.csv", encoding="utf-8-sig")
    want = grid.query("model == 'BERTopic' and K == @DEFAULT_K")["c_v"].iloc[0]
    print(f"Kiểm tra cách chấm: c_v BERTopic K={DEFAULT_K} chấm lại {got:.4f}, đã lưu {want:.4f}")
    if abs(got - want) > 1e-3:
        raise SystemExit("Cách chấm lệch với topic_model.py: dừng để không ghi số sai.")
    return got


def sweep_nmf(docs, texts, eval_dict, ks):
    vec, X = make_tfidf(docs)
    vocab = vec.get_feature_names_out()
    print(f"TF-IDF: {X.shape[0]:,} review × {X.shape[1]:,} từ (min_df={MIN_DF}, max_df={MAX_DF})")
    rows, keep = [], {}
    runs = [(k, "frobenius") for k in ks] + [(DEFAULT_K, "kullback-leibler")]
    for k, loss in runs:
        start = time.perf_counter()
        W, words = fit_nmf(X, vocab, k, loss)
        fit_s = time.perf_counter() - start
        r = score_row("NMF", k, words, texts, eval_dict)
        assign = topic_sizes(W)
        r.update(loss=loss, fit_seconds=round(fit_s, 2),
                 largest_share=float(np.bincount(assign[assign >= 0]).max() / len(assign)),
                 unassigned=int((assign < 0).sum()))
        rows.append(r)
        keep[(k, loss)] = (words, assign)
        print(f"  NMF {loss[:4]:<4} K={k:<3} c_v={r['c_v']:.4f} npmi={r['npmi']:.4f} "
              f"diversity={r['diversity']:.3f} chủ đề lớn nhất {r['largest_share']:.0%} "
              f"(fit {fit_s:.1f}s, tổng {time.perf_counter() - start:.0f}s)")
    return pd.DataFrame(rows), keep, X.shape


# ---------------------------------------------------------------------------
# Biểu đồ
# ---------------------------------------------------------------------------
def plot_three_models(grid: pd.DataFrame, chosen_k: int, path: Path):
    """Ba ô (c_v, NPMI, Diversity), mỗi ô 3 đường BERTopic / LDA / NMF theo K.

    Màu theo slot cố định của bảng phân loại (xanh dương, cam, xanh ngọc) — đã chạy
    validate_palette.py: đạt (CVD ΔE 12,6; thường 23,0). Cam và xanh ngọc dưới 3:1 trên nền trắng
    nên mỗi đường có nhãn tên ở cuối, marker khác nhau, và bảng số liệu nằm trong results.md.
    """
    import matplotlib.pyplot as plt

    series = (("BERTopic", BLUE, "o"), ("LDA", ORANGE, "s"), ("NMF", AQUA, "D"))
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9), dpi=200)
    panels = (("c_v", "Coherence c_v"), ("npmi", "Coherence NPMI"), ("diversity", "Topic Diversity"))
    for ax, (col, title) in zip(axes, panels):
        _style_axes(ax)
        ends = []
        for name, color, marker in series:
            g = grid[grid["model"] == name].sort_values("K")
            ax.plot(g["K"], g[col], color=color, linewidth=2, marker=marker, markersize=6,
                    markeredgecolor="white", markeredgewidth=1.5, label=name)
            ends.append([name, g["K"].iloc[-1], g[col].iloc[-1]])
        # nhãn cuối đường: giãn ra nếu hai nhãn quá gần nhau
        lo, hi = ax.get_ylim()
        gap = (hi - lo) * 0.07
        ends.sort(key=lambda e: e[2])
        for i in range(1, len(ends)):
            ends[i][2] = max(ends[i][2], ends[i - 1][2] + gap)
        for name, x, y in ends:
            ax.annotate(name, (x, y), textcoords="offset points", xytext=(6, 0), va="center",
                        fontsize=9, color=INK)
        ax.axvline(chosen_k, color="#c2c2c2", linewidth=1, linestyle="--", zorder=0)
        ax.text(chosen_k, ax.get_ylim()[1], f" K = {chosen_k}", va="top", fontsize=8, color=INK_2)
        ax.set_title(title, loc="left", fontsize=11, color=INK)
        ax.set_xlabel("Số chủ đề K", fontsize=9, color=INK_2)
        ax.set_xticks(sorted(grid["K"].unique()))
        ax.set_xlim(right=grid["K"].max() + 5)
    axes[0].legend(frameon=False, fontsize=9, loc="lower left", labelcolor=INK)
    fig.suptitle("BERTopic, LDA và NMF: chất lượng chủ đề theo số chủ đề K", x=0.01, ha="left",
                 fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Báo cáo
# ---------------------------------------------------------------------------
def f4(x: float) -> str:
    return f"{x:.4f}"


def results_block(nmf: pd.DataFrame, old: pd.DataFrame, topics: pd.DataFrame, meta: dict) -> str:
    fro = nmf[nmf["loss"] == "frobenius"].sort_values("K")
    kl = nmf[nmf["loss"] == "kullback-leibler"].iloc[0]
    best = fro.loc[fro["c_v"].idxmax()]
    at_k = lambda m: old[(old["model"] == m) & (old["K"] == DEFAULT_K)].iloc[0]  # noqa: E731
    nmf_k = fro[fro["K"] == DEFAULT_K].iloc[0]
    lines = [
        "## Mô hình chủ đề: bổ sung NMF (cải tiến d)",
        "",
        f"Cùng cách chấm như mục \"Mô hình chủ đề\" ở trên: {meta['n_docs']:,} review (còn ít nhất "
        f"{MIN_TOKENS} từ sau khi bỏ stopword, trên {meta['n_all']:,}), cột `text_topic` "
        f"(`src/preprocess.py` {PREPROCESS_VERSION}), cùng dictionary, top {TOP_N} từ mỗi chủ đề. "
        f"Số BERTopic và LDA lấy từ `reports/topic_k_grid.csv` (không huấn luyện lại); kiểm tra: chấm "
        f"lại từ khóa BERTopic K = {DEFAULT_K} ra c_v {meta['check_cv']:.4f}, khớp số đã lưu. "
        f"Tạo bằng `python src/topic_nmf.py --write`.",
        "",
        f"Cấu hình NMF (scikit-learn): TF-IDF {meta['shape'][0]:,} review × {meta['shape'][1]:,} từ "
        f"(bỏ từ có mặt ở < {MIN_DF} review hoặc > {MAX_DF:.0%} review, giống bộ lọc của LDA); "
        f"`init=\"nndsvda\"` (tất định), `random_state={SEED}`, `max_iter={MAX_ITER}`; mất mát "
        "Frobenius cho cả dải K, thêm một lần KL divergence (`solver=\"mu\"`) ở K = "
        f"{DEFAULT_K}. Chủ đề của một review = chủ đề có trọng số lớn nhất trong W.",
        "",
        f"### So sánh ba mô hình ở K = {DEFAULT_K}",
        "",
        "| Mô hình | c_v | NPMI | Diversity |",
        "|---|---|---|---|",
    ]
    for name in ("BERTopic", "LDA"):
        r = at_k(name)
        lines.append(f"| {name} | {f4(r.c_v)} | {f4(r.npmi)} | {r.diversity:.3f} |")
    lines.append(f"| NMF (Frobenius) | {f4(nmf_k.c_v)} | {f4(nmf_k.npmi)} | {nmf_k.diversity:.3f} |")
    lines.append(f"| NMF (KL divergence) | {f4(kl.c_v)} | {f4(kl.npmi)} | {kl.diversity:.3f} |")
    lines += [
        "",
        "### Quét số chủ đề K (NMF, Frobenius)",
        "",
        "| K | c_v | NPMI | Diversity | Chủ đề lớn nhất (% review) | Thời gian huấn luyện (giây) |",
        "|---|---|---|---|---|---|",
    ]
    for r in fro.itertuples():
        lines.append(f"| {r.K} | {f4(r.c_v)} | {f4(r.npmi)} | {r.diversity:.3f} | "
                     f"{r.largest_share:.0%} | {r.fit_seconds:.1f} |")
    lines += [
        "",
        f"K có c_v cao nhất của NMF: **K = {int(best.K)}** (c_v {f4(best.c_v)}, NPMI {f4(best.npmi)}). "
        "Hình: `reports/figures/topic_coherence_k_3models.png` (ba mô hình, ba độ đo theo K).",
        "",
        f"### Từ khóa NMF ở K = {DEFAULT_K} (Frobenius)",
        "",
        "| Chủ đề | Số review | Từ khóa |",
        "|---|---|---|",
    ]
    for r in topics.itertuples():
        lines.append(f"| {r.topic} | {r.count:,} | {r.top_words} |")
    lines += ["", f"{int(nmf_k.unassigned)} review không được gán chủ đề vì mọi từ của chúng đều bị bộ lọc "
                  f"TF-IDF loại (W toàn 0); tổng số review trong bảng là {int(topics['count'].sum()):,}."]
    if INTERPRETATION:
        lines += ["", INTERPRETATION]
    return "\n".join(lines)


def main(args):
    docs, texts, eval_dict, n_all = load_corpus()
    print(f"Review dùng để so sánh: {len(docs):,} / {n_all:,}")
    check_cv = check_scoring(texts, eval_dict)
    ks = sorted(set(KS) | {DEFAULT_K})
    nmf, keep, shape = sweep_nmf(docs, texts, eval_dict, ks)

    words, assign = keep[(DEFAULT_K, "frobenius")]
    counts = np.bincount(assign[assign >= 0], minlength=DEFAULT_K)
    topics = pd.DataFrame({"topic": range(DEFAULT_K), "count": counts,
                           "top_words": [", ".join(w) for w in words]})
    print(f"\nTừ khóa NMF K={DEFAULT_K}:")
    for r in topics.itertuples():
        print(f"  {r.topic:>2} ({r.count:>5,}): {r.top_words}")

    if not args.write:
        print("\nChưa ghi file (thêm --write để ghi).")
        return
    old = pd.read_csv(REPORTS / "topic_k_grid.csv", encoding="utf-8-sig")
    nmf.to_csv(GRID_OUT, index=False, encoding="utf-8-sig")
    topics.to_csv(TOPICS_OUT, index=False, encoding="utf-8-sig")
    grid3 = pd.concat([old, nmf[nmf["loss"] == "frobenius"][old.columns]], ignore_index=True)
    plot_three_models(grid3, DEFAULT_K, FIG_OUT)
    meta = {"n_docs": len(docs), "n_all": n_all, "shape": shape, "check_cv": check_cv}
    write_results_section("TOPIC_NMF", results_block(nmf, old, topics, meta))
    print(f"\nĐã ghi {GRID_OUT.name}, {TOPICS_OUT.name}, {FIG_OUT.name} và mục TOPIC_NMF trong results.md")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="ghi CSV, hình và mục TOPIC_NMF trong results.md")
    main(ap.parse_args())
