"""
absa_baseline.py — Baseline ABSA: TF-IDF + SVM trên UIT-ViSFD (đối chứng cho PhoBERT).

Cách chạy:
    python src/download_visfd.py          # nếu chưa có data/external/visfd.csv
    python src/absa_baseline.py

Thiết kế (giống PhoBERT để so sánh công bằng): 10 bộ phân loại, mỗi khía cạnh 4 lớp
(không nhắc / tích cực / trung tính / tiêu cực), theo data/external/label_config.json.
    - Văn bản: preprocess_classic() trong src/preprocess.py (chuẩn hóa, teencode, tách từ, bỏ dấu câu)
    - Đặc trưng: TF-IDF từ (1–2 gram), có thử thêm TF-IDF ký tự (2–5 gram, chịu được lỗi chính tả)
    - Mô hình: LinearSVC cho từng khía cạnh
    - Chọn tham số trên tập dev (bộ đặc trưng chung; C và class_weight riêng từng khía cạnh),
      huấn luyện trên train, báo cáo trên test. Dùng đúng cách chia train/dev/test gốc.
Đầu ra:
    models/absa_svm/svm_absa.joblib       vectorizer + 10 mô hình + tham số (dùng local, Python 3.12)
    reports/absa_svm_dev_grid.csv         điểm dev của mọi cấu hình đã thử
    reports/absa_svm_per_aspect.csv       kết quả từng khía cạnh trên dev và test
    reports/figures/svm_confusion_test.png
    reports/results.md                    mục "ABSA baseline: TF-IDF + SVM"
"""
import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score
from sklearn.pipeline import FeatureUnion
from sklearn.svm import LinearSVC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate import (encode_labels, evaluate, load_label_config, plot_confusion,  # noqa: E402
                      to_markdown, write_results_section)
from preprocess import PREPROCESS_VERSION, preprocess_classic  # noqa: E402

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
EXTERNAL = ROOT / "data" / "external"
MODEL_DIR = ROOT / "models" / "absa_svm"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

C_GRID = [0.03, 0.1, 0.3, 1.0, 3.0]
CLASS_WEIGHTS = [None, "balanced"]


def make_features(kind: str):
    word = TfidfVectorizer(token_pattern=r"\S+", ngram_range=(1, 2), min_df=2,
                           sublinear_tf=True)
    if kind == "word":
        return word
    char = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=3,
                           sublinear_tf=True)
    return FeatureUnion([("word", word), ("char", char)])


FEATURE_KINDS = ["word", "word+char"]


def load_visfd() -> pd.DataFrame:
    """Đọc ViSFD, thêm cột text đã tiền xử lý (có cache theo phiên bản tiền xử lý)."""
    cache = EXTERNAL / "visfd_preprocessed.csv"
    if cache.exists():
        df = pd.read_csv(cache, encoding="utf-8-sig")
        if df["preprocess_version"].astype(str).eq(PREPROCESS_VERSION).all():
            df["text"] = df["text"].fillna("")
            return df
    df = pd.read_csv(EXTERNAL / "visfd.csv", encoding="utf-8-sig")
    start = time.perf_counter()
    df["text"] = df["comment"].map(preprocess_classic)
    print(f"Tiền xử lý {len(df):,} bình luận: {time.perf_counter() - start:.0f} giây")
    df["preprocess_version"] = PREPROCESS_VERSION
    df.to_csv(cache, index=False, encoding="utf-8-sig")
    return df


def fit_one(X, y, C, class_weight):
    return LinearSVC(C=C, class_weight=class_weight, max_iter=10000,
                     random_state=SEED).fit(X, y)


def tune(texts: dict, Y: dict, cfg: dict) -> tuple[str, dict, pd.DataFrame]:
    """Chọn bộ đặc trưng (theo macro-F1 TB trên dev), rồi C, class_weight cho từng khía cạnh."""
    labels = list(range(len(cfg["classes"])))
    rows = []
    for kind in FEATURE_KINDS:
        vec = make_features(kind)
        Xtr, Xdev = vec.fit_transform(texts["train"]), vec.transform(texts["dev"])
        for j, aspect in enumerate(cfg["aspects"]):
            for C in C_GRID:
                for cw in CLASS_WEIGHTS:
                    pred = fit_one(Xtr, Y["train"][:, j], C, cw).predict(Xdev)
                    rows.append({"features": kind, "aspect": aspect, "C": C,
                                 "class_weight": cw or "none",
                                 "dev_f1": f1_score(Y["dev"][:, j], pred, labels=labels,
                                                    average="macro", zero_division=0)})
        print(f"  Đã thử bộ đặc trưng '{kind}' ({Xtr.shape[1]:,} chiều)")
    grid = pd.DataFrame(rows)
    best = grid.loc[grid.groupby(["features", "aspect"])["dev_f1"].idxmax()]
    by_kind = best.groupby("features")["dev_f1"].mean()
    kind = by_kind.idxmax()
    print("Macro-F1 dev TB (tham số tốt nhất từng khía cạnh): "
          + ", ".join(f"{k} = {v:.4f}" for k, v in by_kind.items()))
    params = {r.aspect: {"C": r.C, "class_weight": None if r.class_weight == "none"
                         else r.class_weight}
              for r in best[best["features"] == kind].itertuples()}
    return kind, params, grid


def predict(bundle: dict, texts: list[str]) -> np.ndarray:
    """Văn bản đã qua preprocess_classic → ma trận (n, 10) lớp."""
    X = bundle["vectorizer"].transform(texts)
    return np.stack([bundle["models"][a].predict(X) for a in bundle["aspects"]], axis=1)


def data_table(df: pd.DataFrame, Y: np.ndarray, cfg: dict) -> str:
    """Bảng mô tả dữ liệu: số câu nhắc mỗi khía cạnh, theo tập và theo cảm xúc."""
    lines = ["| Khía cạnh | Train | Dev | Test | Tích cực | Trung tính | Tiêu cực |",
             "|---|---|---|---|---|---|---|"]
    split = df["split"].to_numpy()
    for j, a in enumerate(cfg["aspects"]):
        y = Y[:, j]
        counts = [int(((split == s) & (y > 0)).sum()) for s in ("train", "dev", "test")]
        pol = [int((y == c).sum()) for c in (1, 2, 3)]
        lines.append(f"| {a} ({cfg['aspect_names_vi'][a]}) | "
                     + " | ".join(f"{v:,}" for v in counts + pol) + " |")
    return "\n".join(lines)


def storage_note(df: pd.DataFrame, Y: np.ndarray, cfg: dict) -> str:
    j = cfg["aspects"].index("STORAGE")
    split = df["split"].to_numpy()
    n = {s: int(((split == s) & (Y[:, j] > 0)).sum()) for s in ("train", "dev", "test")}
    return (f"STORAGE chỉ có {sum(n.values())} câu ({n['dev']} câu trong dev, {n['test']} câu "
            "trong test), nên F1 của khía cạnh này dao động mạnh và kém tin cậy.")


def main():
    cfg = load_label_config()
    for p in (MODEL_DIR, FIGURES):
        p.mkdir(parents=True, exist_ok=True)

    df = load_visfd()
    Y_all = encode_labels(df["label"], cfg)
    texts, Y = {}, {}
    for s in ("train", "dev", "test"):
        mask = (df["split"] == s).to_numpy()
        texts[s], Y[s] = df.loc[mask, "text"].tolist(), Y_all[mask]
    print("Số câu: " + ", ".join(f"{s} {len(texts[s]):,}" for s in texts))

    # ---- Chọn tham số trên dev
    start = time.perf_counter()
    kind, params, grid = tune(texts, Y, cfg)
    grid.to_csv(REPORTS / "absa_svm_dev_grid.csv", index=False, encoding="utf-8-sig")
    print(f"Chọn đặc trưng '{kind}' ({time.perf_counter() - start:.0f} giây dò tham số)")

    # ---- Huấn luyện trên train với tham số đã chọn
    start = time.perf_counter()
    vec = make_features(kind)
    Xtr = vec.fit_transform(texts["train"])
    models = {a: fit_one(Xtr, Y["train"][:, j], **params[a])
              for j, a in enumerate(cfg["aspects"])}
    train_time = time.perf_counter() - start
    bundle = {"vectorizer": vec, "models": models, "aspects": cfg["aspects"],
              "classes": cfg["classes"], "params": params, "features": kind,
              "preprocess": "preprocess_classic", "preprocess_version": PREPROCESS_VERSION}
    joblib.dump(bundle, MODEL_DIR / "svm_absa.joblib")
    (MODEL_DIR / "params.json").write_text(json.dumps(
        {k: v for k, v in bundle.items() if k not in ("vectorizer", "models")},
        ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- Đánh giá
    res = {s: evaluate(Y[s], predict(bundle, texts[s]), cfg) for s in ("dev", "test")}
    per = pd.concat([r["per_aspect"].assign(split=s) for s, r in res.items()])
    per.to_csv(REPORTS / "absa_svm_per_aspect.csv", index=False, encoding="utf-8-sig")
    plot_confusion(res["test"], cfg, FIGURES / "svm_confusion_test.png",
                   "TF-IDF + SVM: ma trận nhầm lẫn trên tập test (số câu; màu = tỷ lệ theo hàng)")

    # ---- Thời gian dự đoán (gồm cả tiền xử lý), CPU
    raw = pd.read_csv(EXTERNAL / "visfd.csv", encoding="utf-8-sig")["comment"]
    sample = raw.sample(1000, random_state=SEED).tolist()
    predict(bundle, [preprocess_classic(sample[1])])  # làm nóng: lần đầu nạp bộ tách từ underthesea
    t0 = time.perf_counter()
    for s in sample[:20]:
        predict(bundle, [preprocess_classic(s)])
    t_one = (time.perf_counter() - t0) / 20
    t0 = time.perf_counter()
    predict(bundle, [preprocess_classic(s) for s in sample])
    t_1000 = time.perf_counter() - t0

    # ---- Báo cáo
    param_lines = ", ".join(f"{a}: C={p['C']}{', balanced' if p['class_weight'] else ''}"
                            for a, p in params.items())
    o_dev, o_test = res["dev"]["overall"], res["test"]["overall"]
    block = "\n".join([
        "## ABSA baseline: TF-IDF + SVM (UIT-ViSFD)",
        "",
        f"Dữ liệu: UIT-ViSFD, chia gốc train/dev/test = {len(texts['train']):,} / "
        f"{len(texts['dev']):,} / {len(texts['test']):,} bình luận. Nhãn: 10 khía cạnh × 4 lớp "
        "(`data/external/label_config.json`). Tiền xử lý `preprocess_classic` phiên bản "
        f"{PREPROCESS_VERSION}. Đánh giá bằng `src/evaluate.py` (dùng chung với PhoBERT).",
        "",
        "### Phân bố nhãn",
        "",
        data_table(df, Y_all, cfg),
        "",
        storage_note(df, Y_all, cfg),
        "",
        "### Cấu hình",
        "",
        f"- Đặc trưng: `{kind}` (TF-IDF từ 1–2 gram"
        + (" + TF-IDF ký tự 2–5 gram" if kind == "word+char" else "")
        + f", sublinear tf), {Xtr.shape[1]:,} chiều. Chọn theo macro-F1 trung bình trên dev.",
        f"- LinearSVC riêng cho từng khía cạnh; C ∈ {C_GRID}, class_weight ∈ {{none, balanced}} "
        "chọn trên dev.",
        f"- Tham số đã chọn: {param_lines}.",
        f"- Huấn luyện {train_time:.1f} giây; dự đoán trên CPU (gồm tiền xử lý, sau lần gọi "
        f"đầu nạp bộ tách từ): 1 review {t_one * 1000:.0f} ms (TB 20 lần), 1.000 review "
        f"{t_1000:.1f} giây.",
        "",
        "Nhận xét: SVM gần như không dự đoán lớp Trung tính (trừ PRICE), vì lớp này ít mẫu và "
        "thường không có từ cảm xúc rõ ràng; phần lớn lỗi còn lại là bỏ sót khía cạnh "
        "(nhãn thật có cảm xúc nhưng dự đoán \"không nhắc\"). STORAGE, DESIGN, SCREEN có F1 thấp nhất.",
        "",
        "### Kết quả trên tập test",
        "",
        to_markdown(res["test"], cfg),
        "",
        f"Trên tập dev: Macro-F1 4 lớp {o_dev['macro_f1_4class']:.4f}, F1 phát hiện khía cạnh "
        f"(micro) {o_dev['detect_f1_micro']:.4f}, F1 cảm xúc (micro) "
        f"{o_dev['sentiment_f1_micro']:.4f}.",
        "",
        "Định nghĩa: F1 (4 lớp) là macro-F1 trên 4 lớp của từng khía cạnh. F1 phát hiện: nhị phân "
        "có nhắc/không nhắc khía cạnh. F1 cảm xúc: macro-F1 trên 3 lớp cảm xúc, câu nhắc khía cạnh "
        "mà mô hình bỏ sót bị tính là sai. Hình: `figures/svm_confusion_test.png`.",
    ])
    write_results_section("ABSA_SVM", block)

    print(f"\nTest: Macro-F1 4 lớp {o_test['macro_f1_4class']:.4f} | "
          f"F1 phát hiện micro {o_test['detect_f1_micro']:.4f} | "
          f"F1 cảm xúc micro {o_test['sentiment_f1_micro']:.4f} | "
          f"đúng cả 10 khía cạnh {o_test['exact_match']:.4f}")
    print(res["test"]["per_aspect"].to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print(f"Dự đoán: 1 review {t_one * 1000:.0f} ms, 1.000 review {t_1000:.1f} s")
    print(f"Đã lưu mô hình: {MODEL_DIR / 'svm_absa.joblib'}")


if __name__ == "__main__":
    main()
