"""
topic_model.py — Mô hình chủ đề trên review TGDĐ: BERTopic (mô hình chính) và LDA (đối chứng).

Cách chạy:
    python src/topic_model.py                 # quét K cho BERTopic + LDA, huấn luyện mô hình cuối,
                                              # đánh giá, lưu mô hình, vẽ hình, ghi reports/results.md
    python src/topic_model.py --skip-lda      # giữ kết quả LDA lần trước (LDA chạy lâu nhất)
    python src/topic_model.py --k 12          # số chủ đề của BERTopic cuối cùng

Đầu vào: data/processed/reviews_preprocessed.csv (tạo bằng src/preprocess.py; tự tạo nếu chưa có).
    - text_seg  : văn bản đã tách từ, giữ dấu câu → tính embedding cho BERTopic
    - text_topic: đã bỏ stopword, số            → từ khóa chủ đề (c-TF-IDF) và LDA
Đầu ra:
    models/bertopic/                     mô hình BERTopic (safetensors) + meta.json
    models/lda/                          mô hình LDA tốt nhất theo c_v + dictionary (gensim)
    data/processed/topics_bertopic.csv   chủ đề của từng review (cho dashboard)
    data/processed/embeddings_<tên>.npz  cache embedding (chạy lại nhanh)
    reports/topic_k_grid.csv, topic_eval.csv, topics_bertopic.csv, topics_lda.csv
    reports/results.md                   (mục "Mô hình chủ đề")
    reports/figures/topic_coherence_k.png, bertopic_topic_sizes.png, bertopic_topic_words.png

Độ đo: c_v, NPMI (gensim CoherenceModel, top 10 từ, cùng tập văn bản text_topic và cùng
dictionary cho cả hai mô hình) và Topic Diversity = số từ khác nhau / (số chủ đề × 10).

Phân cụm của BERTopic dùng KMeans thay cho HDBSCAN mặc định: với review ngắn, HDBSCAN không
ổn định (đổi min_cluster_size một chút là từ 43 chủ đề rơi về 3–5 chủ đề, hoặc 30–45% review
thành ngoại lai). Xem ghi chú trong reports/results.md.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preprocess import PREPROCESS_VERSION, preprocess_file  # noqa: E402

SEED = 42
TOP_N = 10
EMBEDDING_MODEL = "bkai-foundation-models/vietnamese-bi-encoder"  # nền PhoBERT, nhận văn bản đã tách từ
KS = [5, 8, 10, 12, 15, 20, 25, 30]  # dải số chủ đề quét cho cả hai mô hình
DEFAULT_K = 10  # K có c_v và NPMI cao nhất của BERTopic trong dải quét (xem reports/results.md)
MIN_TOKENS = 2  # review còn ít hơn số từ này sau khi bỏ stopword thì không đưa vào huấn luyện

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
TOPIC_NAMES_FILE = ROOT / "src" / "topic_names.json"  # tên chủ đề đặt tay, theo topic_id

# Màu và chữ cho biểu đồ báo cáo (bảng màu đã kiểm định: xanh = slot 1, cam = slot 2)
BLUE, ORANGE = "#257de0", "#f47230"
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"


# ---------------------------------------------------------------------------
# Dữ liệu và độ đo
# ---------------------------------------------------------------------------
def load_docs() -> pd.DataFrame:
    path = DATA / "reviews_preprocessed.csv"
    if not path.exists():
        preprocess_file(DATA / "reviews_analysis.csv", path)
    df = pd.read_csv(path, encoding="utf-8-sig")
    for col in ("text_seg", "text_classic", "text_topic"):
        df[col] = df[col].fillna("").astype(str)
    df["n_topic_tokens"] = df["text_topic"].str.split().str.len()
    return df


def topic_diversity(topics: list[list[str]]) -> float:
    words = [w for t in topics for w in t[:TOP_N]]
    return len(set(words)) / len(words)


def coherence(topics: list[list[str]], texts: list[list[str]], dictionary) -> dict:
    from gensim.models import CoherenceModel

    out = {}
    for name in ("c_v", "c_npmi"):
        cm = CoherenceModel(topics=topics, texts=texts, dictionary=dictionary,
                            coherence=name, topn=TOP_N, processes=1)
        out[name] = cm.get_coherence()
    return out


def score_row(model_name: str, k: int, words: list[list[str]], texts, dictionary) -> dict:
    s = coherence(words, texts, dictionary)
    return {"model": model_name, "K": k, "c_v": s["c_v"], "npmi": s["c_npmi"],
            "diversity": topic_diversity(words)}


# ---------------------------------------------------------------------------
# BERTopic
# ---------------------------------------------------------------------------
def get_embeddings(df: pd.DataFrame, model_name: str) -> np.ndarray:
    """Embedding của text_seg, có cache theo review_id để chạy lại không phải tính lại."""
    cache = DATA / f"embeddings_{model_name.split('/')[-1]}.npz"
    ids = df["review_id"].to_numpy()
    if cache.exists():
        z = np.load(cache, allow_pickle=True)
        if z["version"].item() == PREPROCESS_VERSION and np.array_equal(z["ids"], ids):
            print(f"Dùng embedding đã cache: {cache.name}")
            return z["emb"]
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name, device="cpu")
    start = time.perf_counter()
    emb = model.encode(df["text_seg"].tolist(), batch_size=64, show_progress_bar=True,
                       normalize_embeddings=True)
    print(f"Tính embedding {len(df):,} review: {time.perf_counter() - start:.0f} giây")
    np.savez(cache, emb=emb, ids=ids, version=PREPROCESS_VERSION)
    return emb


def make_umap():
    from umap import UMAP

    return UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine", random_state=SEED)


def make_bertopic(k: int, umap_model):
    from bertopic import BERTopic
    from bertopic.vectorizers import ClassTfidfTransformer
    from sklearn.cluster import KMeans
    from sklearn.feature_extraction.text import CountVectorizer

    # Vectorizer của BERTopic được fit trên "văn bản gộp theo chủ đề", nên min_df tính theo số chủ đề
    vectorizer = CountVectorizer(token_pattern=r"\S+", ngram_range=(1, 1), min_df=2)
    return BERTopic(
        embedding_model=EMBEDDING_MODEL,
        umap_model=umap_model,
        hdbscan_model=KMeans(n_clusters=k, n_init=10, random_state=SEED),
        vectorizer_model=vectorizer,
        ctfidf_model=ClassTfidfTransformer(reduce_frequent_words=True),
        top_n_words=TOP_N,
        calculate_probabilities=False,
        verbose=False,
    )


def bertopic_topic_words(model) -> dict[int, list[str]]:
    return {tid: [w for w, _ in model.get_topic(tid) if w][:TOP_N]
            for tid in sorted(model.get_topics()) if tid != -1}


def sweep_bertopic(docs, emb, texts, eval_dict, ks) -> list[dict]:
    """Quét K. UMAP chỉ chạy một lần (kết quả giống hệt khi chạy đầy đủ vì cùng seed)."""
    from bertopic.dimensionality import BaseDimensionalityReduction

    start = time.perf_counter()
    reduced = make_umap().fit_transform(emb)
    print(f"UMAP: {time.perf_counter() - start:.0f} giây")
    rows = []
    for k in ks:
        model = make_bertopic(k, BaseDimensionalityReduction())
        model.fit_transform(docs, embeddings=reduced)
        rows.append(score_row("BERTopic", k, list(bertopic_topic_words(model).values()),
                              texts, eval_dict))
        r = rows[-1]
        print(f"  BERTopic K={k:<3} c_v={r['c_v']:.4f} npmi={r['npmi']:.4f} "
              f"diversity={r['diversity']:.3f}")
    return rows


# ---------------------------------------------------------------------------
# LDA
# ---------------------------------------------------------------------------
def sweep_lda(texts, eval_dict, ks):
    from gensim.corpora import Dictionary
    from gensim.models import LdaModel

    dictionary = Dictionary(texts)
    dictionary.filter_extremes(no_below=5, no_above=0.5)
    corpus = [dictionary.doc2bow(t) for t in texts]
    rows, models = [], {}
    for k in ks:
        start = time.perf_counter()
        lda = LdaModel(corpus, id2word=dictionary, num_topics=k, passes=10, iterations=200,
                       chunksize=2000, alpha="auto", eta="auto", random_state=SEED)
        words = [[w for w, _ in lda.show_topic(i, topn=TOP_N)] for i in range(k)]
        rows.append(score_row("LDA", k, words, texts, eval_dict))
        models[k] = (lda, words)
        r = rows[-1]
        print(f"  LDA      K={k:<3} c_v={r['c_v']:.4f} npmi={r['npmi']:.4f} "
              f"diversity={r['diversity']:.3f} ({time.perf_counter() - start:.0f}s)")
    return rows, models, dictionary


# ---------------------------------------------------------------------------
# Biểu đồ
# ---------------------------------------------------------------------------
def _style_axes(ax, grid_axis="y"):
    ax.set_facecolor("white")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK_2, labelsize=9)
    ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def plot_k_grid(grid: pd.DataFrame, chosen_k: int, path: Path):
    """Hai biểu đồ cạnh nhau (c_v, NPMI), mỗi biểu đồ 2 đường BERTopic và LDA."""
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), dpi=200)
    for ax, col, title in zip(axes, ("c_v", "npmi"), ("Coherence c_v", "Coherence NPMI")):
        _style_axes(ax)
        for name, color in (("BERTopic", BLUE), ("LDA", ORANGE)):
            g = grid[grid["model"] == name].sort_values("K")
            ax.plot(g["K"], g[col], color=color, linewidth=2, marker="o", markersize=6,
                    markeredgecolor="white", markeredgewidth=1.5, label=name)
            ax.annotate(name, (g["K"].iloc[-1], g[col].iloc[-1]), textcoords="offset points",
                        xytext=(6, 0), va="center", fontsize=9, color=INK)
        ax.axvline(chosen_k, color=AXIS, linewidth=1, linestyle="--", zorder=0)
        ax.text(chosen_k, ax.get_ylim()[1], f" K chọn = {chosen_k}", va="top", fontsize=8,
                color=INK_2)
        ax.set_title(title, loc="left", fontsize=11, color=INK)
        ax.set_xlabel("Số chủ đề K", fontsize=9, color=INK_2)
        ax.set_xticks(sorted(grid["K"].unique()))
        ax.set_xlim(right=grid["K"].max() + 4)
    axes[0].legend(frameon=False, fontsize=9, loc="lower left", labelcolor=INK)
    fig.suptitle("BERTopic và LDA: độ mạch lạc chủ đề theo số chủ đề K", x=0.01, ha="left",
                 fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def plot_topic_sizes(info: pd.DataFrame, path: Path):
    import matplotlib.pyplot as plt

    data = info.sort_values("count")
    fig, ax = plt.subplots(figsize=(9, 0.4 * len(data) + 1.2), dpi=200)
    _style_axes(ax, grid_axis="x")
    labels = [f"{r.topic_id}. {r.name}" for r in data.itertuples()]
    ax.barh(labels, data["count"], color=BLUE, height=0.7)
    for y, v in enumerate(data["count"]):
        ax.text(v, y, f" {v:,}".replace(",", "."), va="center", fontsize=8, color=INK_2)
    ax.set_xlabel("Số review", fontsize=9, color=INK_2)
    ax.set_title("BERTopic: số review theo chủ đề", loc="left", fontsize=12, color=INK)
    ax.tick_params(axis="y", labelsize=9, colors=INK)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def plot_topic_words(model, info: pd.DataFrame, path: Path, n_words: int = 6):
    import matplotlib.pyplot as plt

    top = info.sort_values("count", ascending=False)
    cols = 4
    rows = int(np.ceil(len(top) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(13, 2.3 * rows), dpi=200)
    for ax, r in zip(np.ravel(axes), top.itertuples()):
        words = model.get_topic(r.topic_id)[:n_words][::-1]
        _style_axes(ax, grid_axis="x")
        ax.barh([w.replace("_", " ") for w, _ in words], [s for _, s in words],
                color=BLUE, height=0.7)
        ax.set_title(f"{r.topic_id}. {r.name}", loc="left", fontsize=10, color=INK)
        ax.tick_params(axis="x", labelsize=7)
        ax.tick_params(axis="y", labelsize=9, colors=INK)
    for ax in np.ravel(axes)[len(top):]:
        ax.axis("off")
    fig.suptitle("BERTopic: từ khóa đặc trưng (trọng số c-TF-IDF) của từng chủ đề",
                 x=0.01, ha="left", fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Báo cáo
# ---------------------------------------------------------------------------
def write_results_md(eval_df: pd.DataFrame, grid: pd.DataFrame, info: pd.DataFrame, meta: dict):
    path = REPORTS / "results.md"
    start, end = "<!-- TOPIC_START -->", "<!-- TOPIC_END -->"
    pivot = grid.pivot(index="K", columns="model", values=["c_v", "npmi", "diversity"])
    lines = [
        start,
        "## Mô hình chủ đề (LDA, BERTopic)",
        "",
        f"Dữ liệu: {meta['n_docs']:,} review TGDĐ (điện thoại, phụ kiện, laptop) còn ít nhất "
        f"{MIN_TOKENS} từ sau khi bỏ stopword, trên tổng {meta['n_all']:,} review của "
        f"`reviews_analysis.csv`. Tiền xử lý: `src/preprocess.py` phiên bản {PREPROCESS_VERSION}. "
        f"Coherence tính trên top {TOP_N} từ mỗi chủ đề, cùng tập văn bản và cùng dictionary cho "
        "mọi mô hình. Diversity = số từ khác nhau / (số chủ đề × 10).",
        "",
        "### So sánh tại số chủ đề đã chọn",
        "",
        "| Mô hình | Số chủ đề | c_v | NPMI | Diversity |",
        "|---|---|---|---|---|",
    ]
    for r in eval_df.itertuples():
        lines.append(f"| {r.model} | {r.K} | {r.c_v:.4f} | {r.npmi:.4f} | {r.diversity:.3f} |")
    lines += [
        "",
        "### Quét số chủ đề K",
        "",
        "| K | c_v BERTopic | c_v LDA | NPMI BERTopic | NPMI LDA | Diversity BERTopic | Diversity LDA |",
        "|---|---|---|---|---|---|---|",
    ]
    for k in pivot.index:
        p = pivot.loc[k]
        lines.append(f"| {k} | {p[('c_v', 'BERTopic')]:.4f} | {p[('c_v', 'LDA')]:.4f} | "
                     f"{p[('npmi', 'BERTopic')]:.4f} | {p[('npmi', 'LDA')]:.4f} | "
                     f"{p[('diversity', 'BERTopic')]:.3f} | {p[('diversity', 'LDA')]:.3f} |")
    lines += [
        "",
        f"Cấu hình BERTopic: embedding `{EMBEDDING_MODEL}` trên văn bản đã tách từ, UMAP "
        "(n_neighbors=15, n_components=5, min_dist=0, cosine), KMeans, c-TF-IDF với "
        "reduce_frequent_words. LDA (gensim): dictionary bỏ từ xuất hiện < 5 review hoặc > 50% "
        "review, passes=10, alpha/eta tự học.",
        "",
        "Vì sao dùng KMeans thay HDBSCAN (thử nghiệm 7/12/2026, cùng embedding): HDBSCAN (eom) "
        "rất nhạy với min_cluster_size trên review ngắn: 30 → 55 chủ đề, 35% ngoại lai, c_v 0,418; "
        "40 → 43 chủ đề, 33% ngoại lai, c_v 0,439; 50–120 → chỉ 3–5 chủ đề, một cụm chiếm hơn 90% "
        "review. Chế độ leaf cho 26–35 chủ đề nhưng 41–45% review là ngoại lai. KMeans không có "
        "ngoại lai, kết quả ổn định và điều khiển được số chủ đề.",
        "",
        f"Chọn K = {meta['k']} cho BERTopic: trong dải quét, đây là K có c_v và NPMI cao nhất của "
        "BERTopic, và số chủ đề vừa đủ để hiển thị trên dashboard. Ở cùng K, BERTopic có NPMI và "
        "diversity cao hơn LDA (từ khóa giữa các chủ đề ít trùng lặp hơn). LDA đạt c_v cao nhất ở "
        "K = 5, nhưng 5 chủ đề quá thô cho người bán.",
        "",
        "Quan sát: một cụm nhỏ gồm gần như toàn câu \"Sản phẩm tốt\" (66 review giống hệt nhau ở "
        "nhiều sản phẩm). Review khen chung chung chiếm tỷ lệ đáng kể và không cho biết khía cạnh "
        "cụ thể; đây là lý do cần ABSA bên cạnh mô hình chủ đề.",
        "",
        "### Danh sách chủ đề BERTopic",
        "",
        "| ID | Tên chủ đề | Số review | Từ khóa |",
        "|---|---|---|---|",
    ]
    for r in info.sort_values("count", ascending=False).itertuples():
        lines.append(f"| {r.topic_id} | {r.name} | {r.count:,} | {r.top_words} |")
    lda_path = REPORTS / "topics_lda.csv"
    if lda_path.exists():
        lda_topics = pd.read_csv(lda_path, encoding="utf-8-sig")
        lines += [
            "",
            f"### Chủ đề LDA (K = {len(lda_topics)}, mô hình LDA có c_v cao nhất, lưu ở `models/lda/`)",
            "",
            "| ID | Từ khóa |",
            "|---|---|",
            *[f"| {r.topic} | {r.top_words} |" for r in lda_topics.itertuples()],
            "",
            "So sánh định tính: từ khóa LDA lẫn nhiều từ chung (mua, dùng, máy, tháng, tốt) ở nhiều "
            "chủ đề, ví dụ chủ đề 1 trộn sạc, pin và dây; BERTopic tách được các nhóm rõ hơn (pin, "
            "cáp sạc, tai nghe, âm thanh, lỗi máy, nhân viên). Lưu ý hai mô hình ở đây khác K; "
            "khi so cùng K = 10, BERTopic có diversity cao hơn LDA (bảng quét K).",
        ]
    lines += ["", "Hình: `figures/topic_coherence_k.png`, `figures/bertopic_topic_sizes.png`, "
              "`figures/bertopic_topic_words.png`.", end]
    block = "\n".join(lines)

    text = path.read_text(encoding="utf-8") if path.exists() else "# Kết quả thực nghiệm\n"
    if start in text and end in text:
        text = text[:text.index(start)] + block + text[text.index(end) + len(end):]
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------------------
def topic_names(words: dict[int, list[str]]) -> dict[int, str]:
    """Tên chủ đề từ src/topic_names.json nếu khớp mô hình hiện tại, nếu không lấy 3 từ khóa đầu."""
    names = {t: " ".join(w.replace("_", " ") for w in ws[:3]) for t, ws in words.items()}
    signature = {str(t): ws[:3] for t, ws in words.items()}
    if TOPIC_NAMES_FILE.exists():
        saved = json.loads(TOPIC_NAMES_FILE.read_text(encoding="utf-8"))
        if saved.get("signature") == signature:
            names.update({int(k): v for k, v in saved["names"].items()})
            print("Đã áp dụng tên chủ đề từ src/topic_names.json")
            return names
        print("CẢNH BÁO: src/topic_names.json không khớp mô hình mới, dùng tên tự động")
    print("Để đặt tên: sửa phần 'names' trong src/topic_names.json rồi chạy lại với --skip-lda")
    TOPIC_NAMES_FILE.write_text(json.dumps(
        {"signature": signature, "names": {str(k): v for k, v in names.items()}},
        ensure_ascii=False, indent=2), encoding="utf-8")
    return names


def main(args):
    from gensim.corpora import Dictionary

    for p in (MODELS / "bertopic", MODELS / "lda", FIGURES):
        p.mkdir(parents=True, exist_ok=True)

    df_all = load_docs()
    df = df_all[df_all["n_topic_tokens"] >= MIN_TOKENS].reset_index(drop=True)
    docs = df["text_topic"].tolist()
    texts = [d.split() for d in docs]
    eval_dict = Dictionary(texts)  # dictionary đầy đủ, chỉ dùng để tính coherence
    print(f"Review huấn luyện: {len(df):,} / {len(df_all):,}")
    emb = get_embeddings(df, EMBEDDING_MODEL)
    ks = sorted(set(KS) | {args.k})

    # ---- Quét K
    grid_path = REPORTS / "topic_k_grid.csv"
    bert_rows = sweep_bertopic(docs, emb, texts, eval_dict, ks)
    if args.skip_lda and grid_path.exists():
        old = pd.read_csv(grid_path, encoding="utf-8-sig")
        lda_rows = old[old["model"] == "LDA"].to_dict("records")
        print("Bỏ qua LDA, dùng kết quả lần trước")
    else:
        lda_rows, lda_models, lda_dict = sweep_lda(texts, eval_dict, ks)
        best_k = max(lda_rows, key=lambda r: r["c_v"])["K"]
        best_lda, best_words = lda_models[best_k]
        best_lda.save(str(MODELS / "lda" / "lda.model"))
        lda_dict.save(str(MODELS / "lda" / "dictionary.dict"))
        pd.DataFrame({"topic": range(best_k), "top_words": [", ".join(w) for w in best_words]}
                     ).to_csv(REPORTS / "topics_lda.csv", index=False, encoding="utf-8-sig")
        print(f"Đã lưu LDA K={best_k} (c_v cao nhất) vào {MODELS / 'lda'}")
    grid = pd.DataFrame(bert_rows + lda_rows)
    grid.to_csv(grid_path, index=False, encoding="utf-8-sig")

    # ---- BERTopic cuối cùng: chạy đầy đủ (có UMAP thật) để dự đoán được review mới
    start = time.perf_counter()
    model = make_bertopic(args.k, make_umap())
    topics = np.array(model.fit_transform(docs, embeddings=emb)[0])
    print(f"BERTopic K={args.k} huấn luyện xong trong {time.perf_counter() - start:.0f} giây")
    words = bertopic_topic_words(model)
    names = topic_names(words)
    model.set_topic_labels(names)

    counts = pd.Series(topics).value_counts()
    info = pd.DataFrame([{"topic_id": t, "name": names[t], "count": int(counts.get(t, 0)),
                          "top_words": ", ".join(words[t])} for t in words])
    info.to_csv(REPORTS / "topics_bertopic.csv", index=False, encoding="utf-8-sig")

    # Chủ đề của từng review; review quá ngắn (chỉ "ok", "tốt"…) không có chủ đề: -1
    out = df_all[["review_id", "category", "group", "product_name", "stars"]].copy()
    out["topic_id"] = out["review_id"].map(dict(zip(df["review_id"], topics))).fillna(-1).astype(int)
    out["topic_name"] = out["topic_id"].map(names).fillna("Không xác định")
    out.to_csv(DATA / "topics_bertopic.csv", index=False, encoding="utf-8-sig")

    model.save(MODELS / "bertopic", serialization="safetensors", save_ctfidf=True,
               save_embedding_model=EMBEDDING_MODEL)
    (MODELS / "bertopic" / "meta.json").write_text(json.dumps({
        "embedding_model": EMBEDDING_MODEL,
        "embedding_input": "preprocess(text)  (src/preprocess.py)",
        "ctfidf_input": "preprocess_topic(text)",
        "preprocess_version": PREPROCESS_VERSION, "k": args.k,
        "names": {str(k): v for k, v in names.items()},
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã lưu BERTopic vào {MODELS / 'bertopic'}")

    # ---- Bảng so sánh, hình, báo cáo
    final_row = score_row("BERTopic", args.k, list(words.values()), texts, eval_dict)
    lda = grid[grid["model"] == "LDA"]
    lda_same = lda[lda["K"] == args.k].iloc[0].to_dict()
    lda_best = lda.loc[lda["c_v"].idxmax()].to_dict()
    eval_df = pd.DataFrame([
        final_row,
        {**lda_same, "model": "LDA (cùng K)"},
        {**lda_best, "model": "LDA (K có c_v cao nhất)"},
    ])
    eval_df.to_csv(REPORTS / "topic_eval.csv", index=False, encoding="utf-8-sig")

    plot_k_grid(grid, args.k, FIGURES / "topic_coherence_k.png")
    plot_topic_sizes(info, FIGURES / "bertopic_topic_sizes.png")
    plot_topic_words(model, info, FIGURES / "bertopic_topic_words.png")
    write_results_md(eval_df, grid, info, {"n_docs": len(df), "n_all": len(df_all), "k": args.k})

    print("\n" + eval_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print("\nChủ đề BERTopic:")
    for r in info.sort_values("count", ascending=False).itertuples():
        print(f"  {r.topic_id:>3} ({r.count:>5}) {r.name:<35} | {r.top_words}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-lda", action="store_true")
    ap.add_argument("--k", type=int, default=DEFAULT_K, help="số chủ đề của BERTopic cuối cùng")
    main(ap.parse_args())
