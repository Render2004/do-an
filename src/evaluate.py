"""
evaluate.py — Đọc nhãn UIT-ViSFD và đánh giá mô hình ABSA. DÙNG CHUNG cho SVM (local) và
notebook PhoBERT (Kaggle), để hai mô hình được chấm theo đúng một cách.

Chỉ phụ thuộc numpy, pandas, scikit-learn (matplotlib chỉ khi vẽ). Trên Kaggle: upload file này
cùng label_config.json, rồi `from evaluate import ...`.

Biểu diễn nhãn: ma trận số nguyên (số câu × 10 khía cạnh), mỗi ô là một lớp theo
label_config.json: 0 = không nhắc đến, 1 = tích cực, 2 = trung tính, 3 = tiêu cực.

Các độ đo:
  Theo từng khía cạnh
    - accuracy           : độ chính xác 4 lớp
    - precision/recall/f1: macro trên 4 lớp
    - detect_f1          : F1 phát hiện khía cạnh (nhị phân: có nhắc / không nhắc)
    - sentiment_f1       : macro F1 trên 3 lớp cảm xúc (tích cực/trung tính/tiêu cực), tính cả lỗi
                           bỏ sót hay nhận nhầm khía cạnh (một câu nhắc khía cạnh mà dự đoán
                           "không nhắc" bị tính là sai)
  Tổng
    - macro_f1_4class    : trung bình f1 (4 lớp) của 10 khía cạnh  ← độ đo chính để so sánh
    - detect_f1_macro / detect_f1_micro
    - sentiment_f1_macro : trung bình sentiment_f1 của 10 khía cạnh
    - sentiment_f1_micro : F1 trên mọi cặp (khía cạnh, cảm xúc)
    - exact_match        : tỷ lệ câu đúng cả 10 khía cạnh

Ví dụ:
    cfg = load_label_config()
    y_true = encode_labels(df["label"], cfg)
    res = evaluate(y_true, y_pred, cfg)
    print(to_markdown(res, cfg))
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score, precision_recall_fscore_support

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "data" / "external" / "label_config.json"
_TAG_RE = re.compile(r"\{([^}]*)\}")


# ---------------------------------------------------------------------------
# Nhãn
# ---------------------------------------------------------------------------
def load_label_config(path: str | Path | None = None) -> dict:
    return json.loads(Path(path or DEFAULT_CONFIG).read_text(encoding="utf-8"))


def parse_label(label: str, config: dict) -> np.ndarray:
    """'{BATTERY#Positive};{OTHERS};' → vector 10 số theo thứ tự config['aspects']."""
    idx = {a: i for i, a in enumerate(config["aspects"])}
    sent = config["raw_sentiment_to_class"]
    y = np.zeros(len(idx), dtype=np.int64)
    for tag in _TAG_RE.findall(str(label)):
        if tag in config["ignored_tags"]:
            continue
        aspect, polarity = tag.split("#")
        y[idx[aspect]] = sent[polarity]
    return y


def encode_labels(labels, config: dict) -> np.ndarray:
    """Danh sách chuỗi nhãn → ma trận (n, 10)."""
    return np.stack([parse_label(lab, config) for lab in labels])


def decode_row(row, config: dict) -> list[tuple[str, str]]:
    """Vector 10 lớp → [(khía cạnh, lớp), ...] chỉ gồm khía cạnh được nhắc đến."""
    return [(a, config["classes"][c]) for a, c in zip(config["aspects"], row) if c != 0]


# ---------------------------------------------------------------------------
# Đánh giá
# ---------------------------------------------------------------------------
def _f1(tp: float, fp: float, fn: float) -> float:
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def evaluate(y_true: np.ndarray, y_pred: np.ndarray, config: dict) -> dict:
    """Trả về {'per_aspect': DataFrame, 'overall': dict, 'confusion': mảng (10, 4, 4)}."""
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    assert y_true.shape == y_pred.shape and y_true.shape[1] == len(config["aspects"])
    n_cls = len(config["classes"])
    labels = list(range(n_cls))
    polar = labels[1:]

    rows, cms = [], []
    for j, aspect in enumerate(config["aspects"]):
        t, p = y_true[:, j], y_pred[:, j]
        prec, rec, f1, _ = precision_recall_fscore_support(
            t, p, labels=labels, average="macro", zero_division=0)
        rows.append({
            "aspect": aspect,
            "support": int((t > 0).sum()),
            "accuracy": float((t == p).mean()),
            "precision": prec, "recall": rec, "f1": f1,
            "detect_f1": f1_score(t > 0, p > 0, zero_division=0),
            "sentiment_f1": f1_score(t, p, labels=polar, average="macro", zero_division=0),
        })
        cms.append(confusion_matrix(t, p, labels=labels))
    per = pd.DataFrame(rows)

    gold, pred = y_true > 0, y_pred > 0
    tp_det = (gold & pred).sum()
    tp_pair = ((y_true == y_pred) & gold).sum()
    overall = {
        "n_samples": len(y_true),
        "macro_f1_4class": per["f1"].mean(),
        "accuracy_mean": per["accuracy"].mean(),
        "precision_macro": per["precision"].mean(),
        "recall_macro": per["recall"].mean(),
        "detect_f1_macro": per["detect_f1"].mean(),
        "detect_f1_micro": _f1(tp_det, (pred & ~gold).sum(), (gold & ~pred).sum()),
        "sentiment_f1_macro": per["sentiment_f1"].mean(),
        "sentiment_f1_micro": _f1(tp_pair, (pred & (y_true != y_pred)).sum(),
                                  (gold & (y_true != y_pred)).sum()),
        "exact_match": float((y_true == y_pred).all(axis=1).mean()),
    }
    overall = {k: (int(v) if k == "n_samples" else float(v)) for k, v in overall.items()}
    return {"per_aspect": per, "overall": overall, "confusion": np.stack(cms)}


# ---------------------------------------------------------------------------
# Xuất kết quả
# ---------------------------------------------------------------------------
OVERALL_NAMES = [
    ("macro_f1_4class", "Macro-F1 4 lớp (TB 10 khía cạnh)"),
    ("accuracy_mean", "Accuracy (TB 10 khía cạnh)"),
    ("precision_macro", "Precision macro"),
    ("recall_macro", "Recall macro"),
    ("detect_f1_macro", "F1 phát hiện khía cạnh (macro)"),
    ("detect_f1_micro", "F1 phát hiện khía cạnh (micro)"),
    ("sentiment_f1_macro", "F1 cảm xúc theo khía cạnh (macro)"),
    ("sentiment_f1_micro", "F1 cảm xúc theo khía cạnh (micro)"),
    ("exact_match", "Đúng cả 10 khía cạnh"),
]


def to_markdown(result: dict, config: dict) -> str:
    """Bảng markdown: từng khía cạnh + dòng trung bình, rồi bảng độ đo tổng."""
    per = result["per_aspect"]
    names = config.get("aspect_names_vi", {})
    lines = ["| Khía cạnh | Số câu nhắc | Accuracy | Precision | Recall | F1 (4 lớp) "
             "| F1 phát hiện | F1 cảm xúc |",
             "|---|---|---|---|---|---|---|---|"]
    for r in per.itertuples():
        label = f"{r.aspect} ({names[r.aspect]})" if r.aspect in names else r.aspect
        lines.append(f"| {label} | {r.support:,} | {r.accuracy:.4f} | {r.precision:.4f} | "
                     f"{r.recall:.4f} | {r.f1:.4f} | {r.detect_f1:.4f} | {r.sentiment_f1:.4f} |")
    m = per.mean(numeric_only=True)
    lines.append(f"| **Trung bình** | | {m.accuracy:.4f} | {m.precision:.4f} | {m.recall:.4f} "
                 f"| **{m.f1:.4f}** | {m.detect_f1:.4f} | {m.sentiment_f1:.4f} |")
    lines += ["", "| Độ đo tổng | Giá trị |", "|---|---|"]
    o = result["overall"]
    lines += [f"| {name} | {o[key]:.4f} |" for key, name in OVERALL_NAMES]
    return "\n".join(lines)


def plot_confusion(result: dict, config: dict, path: str | Path, title: str) -> None:
    """Lưới 10 ma trận nhầm lẫn (chuẩn hóa theo hàng = nhãn thật), PNG 200 dpi."""
    import matplotlib.pyplot as plt

    cms = result["confusion"]
    short = ["Không", "Tích cực", "Trung tính", "Tiêu cực"]
    names = config.get("aspect_names_vi", {})
    fig, axes = plt.subplots(2, 5, figsize=(16, 7.2), dpi=200)
    for ax, cm, aspect in zip(axes.ravel(), cms, config["aspects"]):
        norm = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1)
        ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
        for i in range(cm.shape[0]):
            for k in range(cm.shape[1]):
                ax.text(k, i, f"{cm[i, k]}", ha="center", va="center", fontsize=8,
                        color="white" if norm[i, k] > 0.6 else "#191919")
        ax.set_title(names.get(aspect, aspect), fontsize=10, color="#191919", loc="left")
        ax.set_xticks(range(4), short, fontsize=7, rotation=30, color="#666666")
        ax.set_yticks(range(4), short, fontsize=7, color="#666666")
        for s in ax.spines.values():
            s.set_visible(False)
    fig.supxlabel("Dự đoán", fontsize=10, color="#666666")
    fig.supylabel("Nhãn thật", fontsize=10, color="#666666")
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, color="#191919")
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def write_results_section(name: str, block: str,
                          path: str | Path = Path(__file__).resolve().parents[1]
                          / "reports" / "results.md") -> None:
    """Ghi/thay một mục trong reports/results.md, đánh dấu bằng <!-- NAME_START/END -->."""
    path = Path(path)
    start, end = f"<!-- {name}_START -->", f"<!-- {name}_END -->"
    block = f"{start}\n{block.strip()}\n{end}"
    text = path.read_text(encoding="utf-8") if path.exists() else "# Kết quả thực nghiệm\n"
    if start in text and end in text:
        text = text[:text.index(start)] + block + text[text.index(end) + len(end):]
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
