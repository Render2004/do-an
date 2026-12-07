"""
inference.py — Nạp mô hình và dự đoán cho hệ thống: PhoBERT (ABSA) + BERTopic (chủ đề).

    from inference import ReviewAnalyzer
    an = ReviewAnalyzer()                      # nạp PhoBERT ngay, BERTopic nạp khi cần lần đầu
    r = an.analyze("Pin trâu nhưng camera chụp đêm hơi mờ")
    r["aspects"]   → [{"aspect": "CAMERA", "aspect_vi": "Camera", "sentiment": "negative",
                       "sentiment_vi": "Tiêu cực", "label": 3, "confidence": 0.97}, ...]
    r["topic_id"], r["topic_name"]
    df = an.analyze_batch(texts, progress=lambda done, total: ...)   # DataFrame, cùng thứ tự texts

Trong Streamlit, nạp một lần:
    @st.cache_resource
    def get_analyzer():
        return ReviewAnalyzer()

Chế độ MOCK (giao diện chạy được khi chưa có mô hình): ReviewAnalyzer(mock=True) hoặc đặt biến môi
trường ABSA_MOCK=1. Kết quả ngẫu nhiên nhưng cố định theo nội dung review, đúng định dạng thật.

Quy ước (không đổi): 10 khía cạnh theo thứ tự label_config.json; lớp 0 = không nhắc, 1 = tích cực,
2 = trung tính, 3 = tiêu cực. PhoBERT nhận preprocess(text), cắt ở 256 token như lúc huấn luyện
(notebooks/phobert_absa.ipynb). BERTopic: embedding trên preprocess(text) (chuẩn hóa độ dài như lúc
huấn luyện), từ khóa trên preprocess_topic(text); review còn dưới 2 từ sau khi bỏ stopword thì
không gán chủ đề (topic_id = -1), giống src/topic_model.py.

Chạy thử:
    python src/inference.py "Pin trâu nhưng camera chụp đêm hơi mờ"
    python src/inference.py --demo [--mock] [--no-topic]
    python src/inference.py --benchmark            # đo 1 review và 1.000 review trên CPU
"""
import argparse
import json
import os
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from preprocess import PREPROCESS_VERSION, preprocess, topic_from_seg  # noqa: E402

ABSA_DIR = ROOT / "models" / "phobert-absa"
TOPIC_DIR = ROOT / "models" / "bertopic"
LABEL_CONFIG_FALLBACK = ROOT / "data" / "external" / "label_config.json"
TOPIC_NAMES_FILE = ROOT / "src" / "topic_names.json"
MIN_TOPIC_TOKENS = 2          # bằng MIN_TOKENS trong src/topic_model.py
NO_TOPIC_NAME = "Không xác định"
NO_ASPECT_TEXT = "Không nhận ra khía cạnh cụ thể"

# Bật bằng biến môi trường ABSA_MOCK=1; tham số mock= của ReviewAnalyzer được ưu tiên hơn
MOCK = os.environ.get("ABSA_MOCK") == "1"


class ReviewAnalyzer:
    def __init__(self, mock: bool | None = None, use_topic: bool = True, device: str = "cpu"):
        self.mock = MOCK if mock is None else mock
        self.use_topic = use_topic
        self.device = device
        self._topic_model = None
        self._st_model = None

        cfg_path = ABSA_DIR / "label_config.json"
        if not self.mock and not cfg_path.exists():
            raise FileNotFoundError(
                f"Chưa có mô hình PhoBERT ở {ABSA_DIR}. Giải nén phobert_absa_output.zip theo "
                "notebooks/HUONG_DAN_KAGGLE.md, hoặc dùng ReviewAnalyzer(mock=True).")
        self.cfg = json.loads((cfg_path if cfg_path.exists() else LABEL_CONFIG_FALLBACK)
                              .read_text(encoding="utf-8"))
        self.aspects = self.cfg["aspects"]
        self.classes = self.cfg["classes"]
        self.aspect_vi = self.cfg["aspect_names_vi"]
        self.class_vi = self.cfg["class_names_vi"]
        self.n_aspects, self.n_classes = len(self.aspects), len(self.classes)

        if self.mock:
            self.max_len = 256
            self.absa_version = "mock"
            names = json.loads(TOPIC_NAMES_FILE.read_text(encoding="utf-8"))["names"]
            self.topic_names = {int(k): v for k, v in names.items()}
            return

        # Tiền xử lý lệch so với lúc huấn luyện thì mô hình vẫn chạy nhưng sai mà không báo lỗi
        if str(self.cfg.get("preprocess_version")) != PREPROCESS_VERSION:
            raise RuntimeError(f"PhoBERT huấn luyện với tiền xử lý phiên bản {self.cfg.get('preprocess_version')}, "
                               f"src/preprocess.py hiện là {PREPROCESS_VERSION}")
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self._torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(ABSA_DIR)
        self.tokenizer.model_max_length = 10 ** 6     # tự cắt ở max_len bên dưới, tắt cảnh báo độ dài
        self.model = AutoModelForSequenceClassification.from_pretrained(ABSA_DIR).to(device).eval()
        assert self.model.config.num_labels == self.n_aspects * self.n_classes
        self.max_len = int(self.cfg.get("max_len", 256))
        self.absa_version = self.cfg.get("model_version", "phobert-absa")

        meta = json.loads((TOPIC_DIR / "meta.json").read_text(encoding="utf-8"))
        if str(meta.get("preprocess_version")) != PREPROCESS_VERSION:
            raise RuntimeError("BERTopic huấn luyện với phiên bản tiền xử lý khác src/preprocess.py")
        self.topic_names = {int(k): v for k, v in meta["names"].items()}

    # ------------------------------------------------------------------
    # Nạp BERTopic khi cần (khoảng vài giây; lần đầu trên máy mới tải embedding ~540 MB)
    # ------------------------------------------------------------------
    def _load_topic(self):
        if self._topic_model is None:
            from bertopic import BERTopic

            self._topic_model = BERTopic.load(str(TOPIC_DIR))
            # SentenceTransformer bên trong; gọi trực tiếp để chuẩn hóa embedding như lúc huấn luyện
            self._st_model = self._topic_model.embedding_model.embedding_model
        return self._topic_model

    def warmup(self) -> "ReviewAnalyzer":
        """Nạp sẵn BERTopic, bộ tách từ underthesea và chạy thử một câu, để lần phân tích đầu không chậm."""
        if not self.mock and self.use_topic:
            self._load_topic()
        self.analyze("pin trâu máy mượt")
        return self

    @property
    def model_version(self) -> str:
        if self.mock:
            return "mock"
        return f"{self.absa_version}+bertopic-k{len(self.topic_names)}" if self.use_topic else self.absa_version

    def topic_keywords(self, n: int = 10) -> dict[int, list[str]]:
        """Từ khóa của từng chủ đề (từ mô hình BERTopic; MOCK thì lấy từ topic_names.json)."""
        if self.mock:
            sig = json.loads(TOPIC_NAMES_FILE.read_text(encoding="utf-8"))["signature"]
            return {int(k): v[:n] for k, v in sig.items()}
        m = self._load_topic()
        return {t: [w for w, _ in m.get_topic(t)][:n] for t in self.topic_names}

    # ------------------------------------------------------------------
    # Dự đoán
    # ------------------------------------------------------------------
    def _absa(self, segs: list[str], batch_size: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """→ (lớp (n, 10), xác suất lớp đã chọn (n, 10), số token trước khi cắt (n,))."""
        torch, A, C, m = self._torch, self.n_aspects, self.n_classes, self.max_len
        tok = self.tokenizer
        raw = tok(segs, add_special_tokens=False)["input_ids"]
        n_tokens = np.array([len(x) + 2 for x in raw])
        # Cắt giống notebook huấn luyện: giữ <s>, 254 token đầu, </s>
        ids = [[tok.cls_token_id] + x[:m - 2] + [tok.sep_token_id] for x in raw]
        labels = np.zeros((len(ids), A), dtype=np.int64)
        conf = np.zeros((len(ids), A), dtype=np.float32)
        order = np.argsort([len(x) for x in ids], kind="stable")   # gom câu dài gần nhau, ít padding
        with torch.inference_mode():
            for s in range(0, len(order), batch_size):
                idx = order[s:s + batch_size]
                L = max(len(ids[i]) for i in idx)
                x = torch.full((len(idx), L), tok.pad_token_id, dtype=torch.long)
                att = torch.zeros((len(idx), L), dtype=torch.long)
                for r, i in enumerate(idx):
                    x[r, :len(ids[i])] = torch.tensor(ids[i])
                    att[r, :len(ids[i])] = 1
                logits = self.model(input_ids=x.to(self.device), attention_mask=att.to(self.device)).logits
                prob = torch.softmax(logits.float().view(-1, A, C), dim=-1).cpu().numpy()
                labels[idx] = prob.argmax(-1)
                conf[idx] = prob.max(-1)
        return labels, conf, n_tokens

    def _topics(self, segs: list[str]) -> np.ndarray:
        topic_docs = [topic_from_seg(s) for s in segs]
        ok = [i for i, d in enumerate(topic_docs) if len(d.split()) >= MIN_TOPIC_TOKENS]
        out = np.full(len(segs), -1, dtype=np.int64)
        if ok:
            m = self._load_topic()
            emb = self._st_model.encode([segs[i] for i in ok], batch_size=64,
                                        normalize_embeddings=True, show_progress_bar=False)
            topics, _ = m.transform([topic_docs[i] for i in ok], embeddings=emb)
            out[ok] = topics
        return out

    def _mock(self, texts: list[str], segs: list[str]):
        A = self.n_aspects
        labels = np.zeros((len(texts), A), dtype=np.int64)
        conf = np.zeros((len(texts), A), dtype=np.float32)
        topics = np.full(len(texts), -1, dtype=np.int64)
        for i, (t, s) in enumerate(zip(texts, segs)):
            if not s:
                continue
            rng = np.random.default_rng(zlib.crc32(str(t).encode("utf-8")))
            mentioned = rng.random(A) < 0.2
            labels[i] = np.where(mentioned, rng.choice([1, 2, 3], size=A, p=[0.55, 0.1, 0.35]), 0)
            conf[i] = rng.uniform(0.5, 0.99, size=A).round(4)
            if len(topic_from_seg(s).split()) >= MIN_TOPIC_TOKENS:
                topics[i] = rng.integers(len(self.topic_names))
        n_tokens = np.array([len(s.split()) + 2 for s in segs])
        return labels, conf, n_tokens, topics

    def _run(self, texts: list, batch_size: int):
        segs = [preprocess(t) for t in texts]
        if self.mock:
            labels, conf, n_tokens, topics = self._mock(texts, segs)
        else:
            labels, conf, n_tokens = self._absa(segs, batch_size)
            topics = self._topics(segs) if self.use_topic else np.full(len(segs), -1, dtype=np.int64)
        empty = np.array([not s for s in segs])
        labels[empty], conf[empty] = 0, 0.0                        # review rỗng: không có khía cạnh
        return segs, labels, conf, n_tokens, topics

    def format_aspects(self, row, vietnamese: bool = False) -> str:
        """Vector 10 lớp → 'BATTERY:positive; CAMERA:negative' (hoặc 'Pin: Tích cực; ...')."""
        if vietnamese:
            parts = [f"{self.aspect_vi[a]}: {self.class_vi[c]}" for a, c in zip(self.aspects, row) if c]
            return "; ".join(parts) or NO_ASPECT_TEXT
        return "; ".join(f"{a}:{self.classes[c]}" for a, c in zip(self.aspects, row) if c) \
            or "(không có khía cạnh)"

    def analyze_batch(self, texts, batch_size: int = 32, chunk_size: int = 256,
                      progress=None) -> pd.DataFrame:
        """Phân tích nhiều review. progress(done, total) được gọi sau mỗi chunk (cho thanh tiến độ).

        Trả về DataFrame cùng thứ tự với texts. Các cột giống data/processed/predictions_absa.csv
        (10 cột lớp đặt tên theo khía cạnh, conf_<khía cạnh>, aspects_pred, n_aspects, model_version),
        thêm aspects_vi, topic_id, topic_name, n_tokens, truncated, is_empty.
        """
        texts = list(texts)
        parts = []
        for s in range(0, len(texts), chunk_size):
            parts.append(self._run(texts[s:s + chunk_size], batch_size))
            if progress:
                progress(min(s + chunk_size, len(texts)), len(texts))
        if not parts:
            parts = [([], np.zeros((0, self.n_aspects), np.int64), np.zeros((0, self.n_aspects)),
                      np.zeros(0, np.int64), np.zeros(0, np.int64))]
        segs = sum((p[0] for p in parts), [])
        labels, conf, n_tokens, topics = (np.concatenate([p[k] for p in parts]) for k in range(1, 5))

        df = pd.DataFrame(labels, columns=self.aspects)
        for j, a in enumerate(self.aspects):
            df[f"conf_{a}"] = conf[:, j].round(4)
        df["aspects_pred"] = [self.format_aspects(r) for r in labels]
        df["aspects_vi"] = [self.format_aspects(r, vietnamese=True) for r in labels]
        df["n_aspects"] = (labels > 0).sum(axis=1)
        df["topic_id"] = topics
        df["topic_name"] = [self.topic_names.get(int(t), NO_TOPIC_NAME) for t in topics]
        df["n_tokens"] = n_tokens
        df["truncated"] = n_tokens > self.max_len
        df["is_empty"] = [not s for s in segs]
        df["model_version"] = self.model_version
        return df

    def analyze(self, text) -> dict:
        """Phân tích một review → dict cho trang Phân tích nhanh."""
        segs, labels, conf, n_tokens, topics = self._run([text], batch_size=1)
        row, tid = labels[0], int(topics[0])
        aspects = [{"aspect": a, "aspect_vi": self.aspect_vi[a], "sentiment": self.classes[c],
                    "sentiment_vi": self.class_vi[c], "label": int(c), "confidence": float(conf[0, j])}
                   for j, (a, c) in enumerate(zip(self.aspects, row)) if c]
        return {
            "text": "" if text is None else str(text),
            "text_seg": segs[0],
            "is_empty": not segs[0],
            "aspects": aspects,
            "no_aspect": not aspects,
            "labels": row.tolist(),
            "topic_id": tid,
            "topic_name": self.topic_names.get(tid, NO_TOPIC_NAME),
            "n_tokens": int(n_tokens[0]),
            "truncated": bool(n_tokens[0] > self.max_len),
            "model_version": self.model_version,
        }


# ----------------------------------------------------------------------
# Chạy từ dòng lệnh
# ----------------------------------------------------------------------
DEMO = [
    "Pin trâu nhưng camera chụp đêm hơi mờ, giá hơi cao",
    "Nhân viên tư vấn nhiệt tình, giao hàng nhanh",
    "Máy nóng, lag khi chơi game, màn hình đẹp",
    "ok",
    "😄😄😄",
    "",
]


def print_result(r: dict, max_len: int) -> None:
    print(f"\n{r['text']!r}")
    if r["is_empty"]:
        print("  (review rỗng sau tiền xử lý)")
    for a in r["aspects"]:
        print(f"  {a['aspect_vi']:20s} {a['sentiment_vi']:11s} {a['confidence']:.2f}")
    if r["no_aspect"] and not r["is_empty"]:
        print(f"  {NO_ASPECT_TEXT}")
    print(f"  Chủ đề: {r['topic_id']} – {r['topic_name']}"
          + (f" | dài {r['n_tokens']} token, chỉ phân tích {max_len} token đầu" if r["truncated"] else ""))


def benchmark(an: ReviewAnalyzer, n: int) -> None:
    texts = pd.read_csv(ROOT / "data" / "processed" / "reviews_analysis.csv",
                        encoding="utf-8-sig").query("category == 'dien_thoai'")["content"].tolist()
    an.analyze(texts[0])                                   # làm nóng: nạp bộ tách từ, BERTopic
    times = []
    for t in texts[1:21]:
        s = time.perf_counter()
        an.analyze(t)
        times.append(time.perf_counter() - s)
    print(f"1 review: trung bình {np.mean(times) * 1000:.0f} ms, lớn nhất {np.max(times) * 1000:.0f} ms (20 lần)")
    batch = (texts * (n // len(texts) + 1))[:n]
    s = time.perf_counter()
    an.analyze_batch(batch)
    el = time.perf_counter() - s
    print(f"{n:,} review: {el:.1f} giây ({el / n * 1000:.1f} ms/review)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="*", help="review cần phân tích")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--no-topic", action="store_true")
    ap.add_argument("--benchmark", action="store_true")
    ap.add_argument("--n", type=int, default=1000, help="số review khi --benchmark")
    a = ap.parse_args()

    start = time.perf_counter()
    analyzer = ReviewAnalyzer(mock=a.mock or None, use_topic=not a.no_topic)
    print(f"Nạp mô hình: {time.perf_counter() - start:.1f} giây | phiên bản {analyzer.model_version}")
    if a.benchmark:
        benchmark(analyzer, a.n)
    else:
        for t in (a.text or DEMO):
            print_result(analyzer.analyze(t), analyzer.max_len)
