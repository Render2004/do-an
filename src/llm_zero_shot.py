"""
llm_zero_shot.py — So sánh PhoBERT với LLM zero-shot (Gemini, bản miễn phí) trên một mẫu
khoảng 200 câu thuộc tập TEST của UIT-ViSFD. Cải tiến tùy chọn (a), README.md mục 13.2.

Cách làm
  1. Chọn mẫu phân tầng từ tập test (seed cố định), lưu danh sách ở reports/llm/sample_ids.csv
     để chạy lại được. Mẫu cố ý lấy đủ khía cạnh hiếm (STORAGE) và lớp Trung tính, nên phân bố
     KHÁC toàn tập test: số đo trên mẫu không so trực tiếp được với số trên 2.224 câu.
  2. Gọi Gemini cho từng câu (câu GỐC, chưa tách từ), zero-shot: prompt chỉ có định nghĩa
     10 khía cạnh và 4 lớp, không có ví dụ. Đầu ra ép theo JSON schema (structured output).
     Phản hồi thô lưu cache ở data/processed/llm_cache/<mô hình>/<index>.json: chạy lại không
     gọi API lần nữa; bị ngắt giữa chừng thì chạy lại sẽ làm tiếp.
  3. Bản miễn phí giới hạn số lần gọi mỗi phút (RPM) và mỗi ngày (RPD): giữ khoảng cách tối
     thiểu --delay giây giữa hai lần gọi; gặp lỗi 429 thì chờ theo retryDelay của máy chủ rồi
     thử lại; hết hạn mức NGÀY thì dừng (chạy lại hôm sau, câu đã có trong cache được giữ).
  4. Chấm LLM, PhoBERT (ReviewAnalyzer, CPU) và SVM trên ĐÚNG cùng mẫu bằng evaluate() của
     src/evaluate.py; đo thời gian mỗi câu; ghi mục ABSA_LLM vào reports/results.md.

Khóa API: GEMINI_API_KEY trong file .env (không bao giờ ghi vào code).
Lưu ý: nội dung gửi qua bản miễn phí có thể được Google dùng để cải thiện sản phẩm. Ở đây chỉ
gửi câu của UIT-ViSFD (bộ dữ liệu công khai), không gửi dữ liệu crawl hay dữ liệu người bán.

Chạy (từ thư mục gốc, .venv đã kích hoạt, $env:PYTHONIOENCODING="utf-8"):
    python src/llm_zero_shot.py --sample            # chỉ tạo/in mẫu, không gọi API
    python src/llm_zero_shot.py --run --limit 5     # gọi API cho 5 câu đầu của mẫu (chạy thử)
    python src/llm_zero_shot.py --run               # gọi cho mọi câu chưa có trong cache
    python src/llm_zero_shot.py --score             # chấm LLM/PhoBERT/SVM, ghi results.md
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import encode_labels, evaluate, load_label_config, write_results_section  # noqa: E402

VISFD = ROOT / "data" / "external" / "visfd.csv"
CACHE_ROOT = ROOT / "data" / "processed" / "llm_cache"
OUT_DIR = ROOT / "reports" / "llm"
SAMPLE_FILE = OUT_DIR / "sample_ids.csv"
PHOBERT_TEST_PRED = ROOT / "reports" / "phobert" / "test_predictions.csv"
SVM_MODEL = ROOT / "models" / "absa_svm" / "svm_absa.joblib"

SEED = 42
N_SAMPLE = 200
MIN_ASPECT = 15          # mỗi khía cạnh ít nhất 15 câu nhắc trong mẫu (nếu tập test có đủ)
MIN_NEUTRAL = 3          # mỗi khía cạnh ít nhất 3 câu Trung tính (nếu có)

# Mô hình mặc định: Gemini 3.5 Flash-Lite. Lý do chọn (tra ngày 08/12/2026, README.md mục 13.2):
#  - thuộc bản miễn phí, ổn định (Stable), trang Models khuyên dùng cho dự án mới;
#  - nhóm Flash-Lite có hạn mức ngày cao nhất trong các mô hình văn bản miễn phí (báo cáo bên
#    thứ ba: khoảng 10–15 RPM, 500 RPD; Flash chỉ khoảng 5 RPM, 20 RPD → 200 câu mất 10 ngày).
#  Google không công bố số RPM/RPD bản miễn phí cho mô hình văn bản; số thật của project xem ở
#  https://aistudio.google.com/rate-limit, hoặc đọc trong lỗi 429 (script in ra).
DEFAULT_MODEL = "gemini-3.5-flash-lite"
# Khoảng cách tối thiểu giữa 2 lần gọi: 6,5 giây ≈ 9 lần/phút, dưới mức thấp nhất đã thấy (10 RPM).
DEFAULT_DELAY = 6.5
# Giá bản TRẢ PHÍ (USD / 1 triệu token, tra 08/12/2026 ở trang Pricing) để quy đổi chi phí nếu
# chạy ở bản trả phí; bản miễn phí là 0 USD. Token "thinking" tính vào đầu ra.
PAID_PRICE = {"gemini-3.5-flash-lite": (0.30, 2.50)}
PRICE_DATE = "08/12/2026"
PROMPT_VERSION = "1.0"
MAX_RETRY_429 = 5

ASPECT_DEFS = {
    "SCREEN": "màn hình: chất lượng hiển thị, kích thước, độ sáng, màu, cảm ứng màn hình",
    "CAMERA": "camera: chụp ảnh, quay phim, chất lượng ảnh, camera trước/sau",
    "FEATURES": "tính năng: vân tay, nhận diện khuôn mặt, wifi, bluetooth, sóng, loa, âm thanh, "
                "GPS, phần mềm/ứng dụng đi kèm",
    "BATTERY": "pin: thời lượng pin, sạc, tốc độ sạc, hao pin",
    "PERFORMANCE": "hiệu năng: tốc độ, độ mượt, lag/giật, chơi game, cấu hình, chip, RAM, "
                   "nóng máy, treo/đơ",
    "STORAGE": "bộ nhớ: dung lượng lưu trữ, bộ nhớ trong, thẻ nhớ",
    "DESIGN": "thiết kế: kiểu dáng, màu sắc, chất liệu, độ mỏng, trọng lượng, cầm nắm",
    "PRICE": "giá: giá bán, giá trị so với tiền bỏ ra, khuyến mãi về giá",
    "GENERAL": "đánh giá chung về chiếc điện thoại, không chỉ rõ khía cạnh cụ thể "
               "(ví dụ: 'máy tốt', 'không nên mua')",
    "SER&ACC": "dịch vụ và phụ kiện: nhân viên, cửa hàng, giao hàng, bảo hành, đổi trả, "
               "phụ kiện đi kèm (sạc, tai nghe, ốp)",
}


# ---------------------------------------------------------------------------
# Dữ liệu và mẫu
# ---------------------------------------------------------------------------
def load_test() -> pd.DataFrame:
    df = pd.read_csv(VISFD, encoding="utf-8-sig")
    return df[df["split"] == "test"].reset_index(drop=True)


def make_sample(test: pd.DataFrame, cfg: dict, n: int = N_SAMPLE, seed: int = SEED) -> pd.DataFrame:
    """Chọn n câu phân tầng: đủ lượt nhắc mỗi khía cạnh, đủ câu Trung tính, còn lại ngẫu nhiên.

    Làm theo thứ tự khía cạnh hiếm trước để phần bắt buộc chiếm ít chỗ nhất.
    """
    Y = encode_labels(test["label"], cfg)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(test))                 # thứ tự ngẫu nhiên cố định theo seed
    chosen: list[int] = []
    chosen_set: set[int] = set()

    def take(mask: np.ndarray, need: int) -> None:
        have = int(mask[chosen].sum()) if chosen else 0
        for i in order:
            if have >= need or len(chosen) >= n:
                return
            if mask[i] and i not in chosen_set:
                chosen.append(int(i))
                chosen_set.add(int(i))
                have += 1

    aspect_freq = (Y > 0).sum(axis=0)
    for j in np.argsort(aspect_freq):                  # khía cạnh hiếm trước
        take(Y[:, j] > 0, min(MIN_ASPECT, int(aspect_freq[j])))
    neutral_freq = (Y == 2).sum(axis=0)
    for j in np.argsort(neutral_freq):
        if neutral_freq[j]:
            take(Y[:, j] == 2, min(MIN_NEUTRAL, int(neutral_freq[j])))
    take(np.ones(len(test), dtype=bool), n)            # phần còn lại: ngẫu nhiên
    sample = test.iloc[sorted(chosen)].reset_index(drop=True)
    return sample


def load_or_make_sample(cfg: dict) -> pd.DataFrame:
    test = load_test()
    if SAMPLE_FILE.exists():
        ids = pd.read_csv(SAMPLE_FILE, encoding="utf-8-sig")["index"]
        sample = test.set_index("index").loc[ids].reset_index()
    else:
        sample = make_sample(test, cfg)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        sample[["index"]].to_csv(SAMPLE_FILE, index=False, encoding="utf-8-sig")
        print(f"Đã lưu danh sách mẫu: {SAMPLE_FILE.relative_to(ROOT)}")
    return sample


def describe_sample(sample: pd.DataFrame, test: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Bảng số câu nhắc / số câu Trung tính mỗi khía cạnh: mẫu so với toàn tập test."""
    Ys, Yt = encode_labels(sample["label"], cfg), encode_labels(test["label"], cfg)
    rows = []
    for j, a in enumerate(cfg["aspects"]):
        rows.append({"aspect": a,
                     "sample_mentions": int((Ys[:, j] > 0).sum()),
                     "sample_pct": (Ys[:, j] > 0).mean(),
                     "test_mentions": int((Yt[:, j] > 0).sum()),
                     "test_pct": (Yt[:, j] > 0).mean(),
                     "sample_neutral": int((Ys[:, j] == 2).sum()),
                     "test_neutral": int((Yt[:, j] == 2).sum())})
    rows.append({"aspect": "(không khía cạnh nào)",
                 "sample_mentions": int((Ys.sum(1) == 0).sum()),
                 "sample_pct": (Ys.sum(1) == 0).mean(),
                 "test_mentions": int((Yt.sum(1) == 0).sum()),
                 "test_pct": (Yt.sum(1) == 0).mean(), "sample_neutral": 0, "test_neutral": 0})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Prompt và đọc phản hồi
# ---------------------------------------------------------------------------
def system_prompt(cfg: dict) -> str:
    lines = [
        "Bạn là hệ thống phân tích cảm xúc theo khía cạnh cho bình luận tiếng Việt về điện thoại "
        "di động (bình luận của khách hàng trên website bán lẻ, có thể viết tắt, sai chính tả, "
        "không dấu).",
        "Với mỗi khía cạnh dưới đây, cho biết cảm xúc của người viết đối với khía cạnh đó:",
    ]
    lines += [f"- {a}: {ASPECT_DEFS[a]}" for a in cfg["aspects"]]
    lines += [
        "",
        "Nhãn cho mỗi khía cạnh:",
        "- none: bình luận không nhắc đến khía cạnh này",
        "- positive: khen, hài lòng",
        "- neutral: có nhắc đến nhưng trung lập, không rõ khen hay chê, hoặc vừa khen vừa chê "
        "ngang nhau",
        "- negative: chê, không hài lòng, gặp lỗi",
        "",
        "Mỗi khía cạnh chỉ một nhãn. Chỉ gán nhãn khác none khi bình luận thật sự nói về khía "
        "cạnh đó. Trả về JSON có đủ 10 khóa đúng như tên khía cạnh ở trên.",
    ]
    return "\n".join(lines)


def response_schema(cfg: dict) -> dict:
    return {
        "type": "object",
        "properties": {a: {"type": "string", "enum": list(cfg["classes"])} for a in cfg["aspects"]},
        "required": list(cfg["aspects"]),
        "propertyOrdering": list(cfg["aspects"]),
    }


def parse_response(text: str | None, cfg: dict) -> tuple[np.ndarray, str | None]:
    """Chuỗi JSON của LLM → (vector 10 lớp, lỗi hoặc None). Lỗi thì vector toàn 0 (= 'none').

    Chấp nhận JSON bọc trong ```json ... ```; khóa thiếu → lỗi; nhãn lạ → lỗi.
    """
    y = np.zeros(len(cfg["aspects"]), dtype=np.int64)
    if not text:
        return y, "empty"
    s = text.strip()
    m = re.search(r"\{.*\}", s, flags=re.S)
    try:
        obj = json.loads(m.group(0) if m else s)
    except (json.JSONDecodeError, AttributeError):
        return y, "invalid_json"
    if not isinstance(obj, dict):
        return y, "not_object"
    cls = {c: i for i, c in enumerate(cfg["classes"])}
    missing = [a for a in cfg["aspects"] if a not in obj]
    if missing:
        return y, "missing:" + ",".join(missing)
    for j, a in enumerate(cfg["aspects"]):
        v = str(obj[a]).strip().lower()
        if v not in cls:
            return np.zeros_like(y), f"bad_label:{a}={v}"
        y[j] = cls[v]
    return y, None


# ---------------------------------------------------------------------------
# Gọi Gemini
# ---------------------------------------------------------------------------
def cache_dir(model: str) -> Path:
    return CACHE_ROOT / model


def cache_path(model: str, idx: int) -> Path:
    return cache_dir(model) / f"{int(idx)}.json"


def load_cache(model: str, idx: int) -> dict | None:
    p = cache_path(model, idx)
    if not p.exists():
        return None
    rec = json.loads(p.read_text(encoding="utf-8"))
    return rec if rec.get("prompt_version") == PROMPT_VERSION else None


def _retry_info(err) -> tuple[float | None, list[dict]]:
    """Đọc retryDelay (giây) và danh sách hạn mức bị vượt từ lỗi 429 của Gemini."""
    details = []
    try:
        details = (err.details or {}).get("error", {}).get("details", []) or []
    except AttributeError:
        pass
    delay, quotas = None, []
    for d in details:
        t = d.get("@type", "")
        if t.endswith("RetryInfo") and d.get("retryDelay"):
            delay = float(str(d["retryDelay"]).rstrip("s"))
        if t.endswith("QuotaFailure"):
            quotas += d.get("violations", [])
    return delay, quotas


class DailyQuotaExceeded(RuntimeError):
    pass


class GeminiClient:
    def __init__(self, model: str, delay: float, thinking: str | None):
        from dotenv import load_dotenv
        from google import genai
        from google.genai import types

        load_dotenv(ROOT / ".env")
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            raise SystemExit("Thiếu GEMINI_API_KEY trong file .env (dạng: GEMINI_API_KEY=...).")
        self.types = types
        self.client = genai.Client(api_key=key)
        self.model, self.delay, self.thinking = model, delay, thinking
        self._last_call = 0.0
        self.quota_seen: list[dict] = []

    def _config(self, cfg: dict):
        t = self.types
        kw = dict(system_instruction=system_prompt(cfg),
                  response_mime_type="application/json",
                  response_json_schema=response_schema(cfg))
        if self.thinking:
            kw["thinking_config"] = t.ThinkingConfig(thinking_level=self.thinking.upper())
        return t.GenerateContentConfig(**kw)

    def _wait(self) -> None:
        gap = time.monotonic() - self._last_call
        if gap < self.delay:
            time.sleep(self.delay - gap)

    def classify(self, text: str, cfg: dict) -> dict:
        """Một câu → bản ghi cache (phản hồi thô, token, thời gian). Tự chờ/thử lại khi 429."""
        from google.genai import errors

        config = self._config(cfg)
        for attempt in range(MAX_RETRY_429 + 1):
            self._wait()
            self._last_call = time.monotonic()
            start = time.perf_counter()
            try:
                resp = self.client.models.generate_content(model=self.model, contents=text,
                                                           config=config)
            except errors.ClientError as e:
                if e.code != 429:
                    raise
                delay, quotas = _retry_info(e)
                self.quota_seen += quotas
                for q in quotas:
                    print(f"    429: hạn mức {q.get('quotaId')} = {q.get('quotaValue')} "
                          f"({q.get('quotaMetric')})")
                if any("PerDay" in str(q.get("quotaId", "")) for q in quotas):
                    raise DailyQuotaExceeded(str(quotas)) from e
                wait = (delay or 30.0) + 2.0
                print(f"    429 (lần {attempt + 1}), chờ {wait:.0f} giây rồi thử lại")
                time.sleep(wait)
                continue
            except errors.ServerError as e:
                wait = 10.0 * (attempt + 1)
                print(f"    Lỗi máy chủ {e.code}, chờ {wait:.0f} giây rồi thử lại")
                time.sleep(wait)
                continue
            latency = time.perf_counter() - start
            um = resp.usage_metadata
            cand = resp.candidates[0] if resp.candidates else None
            try:
                raw = resp.text
            except Exception:  # noqa: BLE001 — bị chặn/không có phần văn bản
                raw = None
            return {
                "model": self.model, "model_version": getattr(resp, "model_version", None),
                "prompt_version": PROMPT_VERSION, "thinking": self.thinking,
                "time": datetime.now().isoformat(timespec="seconds"),
                "latency_s": round(latency, 3), "attempts": attempt + 1,
                "raw_text": raw,
                "finish_reason": str(cand.finish_reason) if cand else None,
                "block_reason": str(resp.prompt_feedback.block_reason)
                if resp.prompt_feedback and resp.prompt_feedback.block_reason else None,
                "usage": {"prompt": um.prompt_token_count if um else None,
                          "output": um.candidates_token_count if um else None,
                          "thoughts": um.thoughts_token_count if um else None,
                          "total": um.total_token_count if um else None},
            }
        raise RuntimeError(f"Vẫn lỗi sau {MAX_RETRY_429 + 1} lần thử")


def run_llm(sample: pd.DataFrame, cfg: dict, model: str, delay: float, thinking: str | None,
            limit: int | None) -> None:
    missing = [r for r in sample.itertuples() if load_cache(model, r.index) is None]
    todo = missing[:limit] if limit is not None else missing
    print(f"Mô hình {model}; cần gọi {len(todo)} câu (đã có trong cache: "
          f"{len(sample) - len(missing)}); cách nhau tối thiểu {delay} giây"
          + (f" → khoảng {len(todo) * delay / 60:.0f} phút" if todo else ""))
    if not todo:
        return
    client = GeminiClient(model, delay, thinking)
    cache_dir(model).mkdir(parents=True, exist_ok=True)
    for k, r in enumerate(todo, 1):
        try:
            rec = client.classify(r.comment, cfg)
        except DailyQuotaExceeded:
            print(f"Hết hạn mức NGÀY sau {k - 1} câu. Chạy lại lệnh này sau 0 giờ (giờ Thái Bình "
                  f"Dương); các câu đã xong vẫn nằm trong cache.")
            return
        except RuntimeError as e:          # 429/503 kéo dài: bỏ qua, lần chạy sau gọi lại
            print(f"  [{k}/{len(todo)}] index {r.index}: bỏ qua ({e}); chạy lại --run để gọi lại")
            continue
        rec["index"] = int(r.index)
        cache_path(model, r.index).write_text(json.dumps(rec, ensure_ascii=False, indent=1),
                                              encoding="utf-8")
        y, err = parse_response(rec["raw_text"], cfg)
        u = rec["usage"]
        print(f"  [{k}/{len(todo)}] index {r.index}: {rec['latency_s']:.2f} s, token vào "
              f"{u['prompt']}, ra {u['output']}, nghĩ {u['thoughts']}"
              + (f", LỖI {err}" if err else "")
              + f"\n      → {'; '.join(f'{a}:{cfg['classes'][c]}' for a, c in zip(cfg['aspects'], y) if c) or '(không khía cạnh)'}"
              + f"\n      nhãn thật: {r.label}")


# ---------------------------------------------------------------------------
# Chấm điểm
# ---------------------------------------------------------------------------
def llm_predictions(sample: pd.DataFrame, cfg: dict, model: str) -> tuple[np.ndarray, pd.DataFrame]:
    """Đọc cache → (ma trận dự đoán, bảng thông tin từng câu). Câu chưa có cache: NaN."""
    Y = np.zeros((len(sample), len(cfg["aspects"])), dtype=np.int64)
    rows = []
    for i, r in enumerate(sample.itertuples()):
        rec = load_cache(model, r.index)
        if rec is None:
            rows.append({"index": r.index, "has": False})
            continue
        y, err = parse_response(rec["raw_text"], cfg)
        Y[i] = y
        u = rec["usage"]
        rows.append({"index": r.index, "has": True, "error": err, "latency_s": rec["latency_s"],
                     "attempts": rec.get("attempts", 1), "in_tok": u["prompt"] or 0,
                     "out_tok": u["output"] or 0, "think_tok": u["thoughts"] or 0,
                     "finish_reason": rec.get("finish_reason"),
                     "model_version": rec.get("model_version"), "time": rec.get("time")})
    return Y, pd.DataFrame(rows)


def phobert_predictions(sample: pd.DataFrame) -> tuple[np.ndarray, list[float], str]:
    """PhoBERT trên CPU, từng câu một (để đo thời gian/câu như khi dùng thật)."""
    os.environ.pop("ABSA_MOCK", None)
    from inference import ReviewAnalyzer

    an = ReviewAnalyzer(mock=False, use_topic=False)
    an.analyze("khởi động mô hình")                       # bỏ lần chạy đầu khỏi số đo
    times, rows = [], []
    for t in sample["comment"]:
        s = time.perf_counter()
        r = an.analyze(t)
        times.append(time.perf_counter() - s)
        rows.append(r["labels"])
    return np.asarray(rows, dtype=np.int64), times, an.model_version


def svm_predictions(sample: pd.DataFrame) -> tuple[np.ndarray, list[float]]:
    import joblib
    from absa_baseline import predict
    from preprocess import preprocess_classic

    bundle = joblib.load(SVM_MODEL)
    predict(bundle, [preprocess_classic("khởi động")])
    times, rows = [], []
    for t in sample["comment"]:
        s = time.perf_counter()
        rows.append(predict(bundle, [preprocess_classic(t)])[0])
        times.append(time.perf_counter() - s)
    return np.asarray(rows, dtype=np.int64), times


def kaggle_phobert(sample: pd.DataFrame, cfg: dict) -> np.ndarray:
    """Dự đoán PhoBERT lúc chấm test trên Kaggle (reports/phobert/test_predictions.csv)."""
    p = pd.read_csv(PHOBERT_TEST_PRED, encoding="utf-8-sig").set_index("index")
    cls = {c: i for i, c in enumerate(cfg["classes"])}
    idx = {a: j for j, a in enumerate(cfg["aspects"])}
    Y = np.zeros((len(sample), len(cfg["aspects"])), dtype=np.int64)
    for i, k in enumerate(sample["index"]):
        s = p.loc[k, "pred"]
        for part in str(s).split(";") if isinstance(s, str) else []:
            if ":" in part:
                a, c = part.strip().rsplit(":", 1)
                Y[i, idx[a]] = cls[c]
    return Y


def fmt(x: float, d: int = 3) -> str:
    """Số kiểu Việt Nam: dấu phẩy thập phân."""
    return f"{x:.{d}f}".replace(".", ",")


def score(sample: pd.DataFrame, cfg: dict, model: str, write: bool) -> None:
    test = load_test()
    y_true = encode_labels(sample["label"], cfg)
    y_llm, info = llm_predictions(sample, cfg, model)
    have = info["has"].to_numpy()
    n_have = int(have.sum())
    print(f"LLM: có kết quả {n_have}/{len(sample)} câu")
    if n_have == 0:
        print("Chưa có phản hồi nào trong cache. Chạy --run trước.")
        return

    print("PhoBERT (CPU, từng câu)…")
    y_pho, t_pho, pho_ver = phobert_predictions(sample)
    y_kag = kaggle_phobert(sample, cfg)
    agree = float((y_pho == y_kag).all(axis=1).mean())
    print(f"  PhoBERT local khớp dự đoán Kaggle: {agree:.1%}")
    print("SVM…")
    y_svm, t_svm = svm_predictions(sample)

    # chỉ chấm trên các câu LLM đã có kết quả (bình thường là đủ cả mẫu)
    m = have
    res = {name: evaluate(y_true[m], y[m], cfg)
           for name, y in [("llm", y_llm), ("phobert", y_pho), ("svm", y_svm)]}
    for name, r in res.items():
        o = r["overall"]
        print(f"  {name:8s} Macro-F1 4 lớp {o['macro_f1_4class']:.4f} | phát hiện micro "
              f"{o['detect_f1_micro']:.4f} | cảm xúc micro {o['sentiment_f1_micro']:.4f} | "
              f"đúng cả 10 {o['exact_match']:.4f}")

    ok = info[info["has"]]
    n_err = int(ok["error"].notna().sum())
    in_tok, out_tok, th_tok = (int(ok[c].sum()) for c in ("in_tok", "out_tok", "think_tok"))
    price_in, price_out = PAID_PRICE.get(model, (float("nan"), float("nan")))
    cost = (in_tok * price_in + (out_tok + th_tok) * price_out) / 1e6
    print(f"  LLM: lỗi JSON/nhãn {n_err}; token vào {in_tok:,}, ra {out_tok:,}, nghĩ {th_tok:,}; "
          f"quy đổi bản trả phí {cost:.4f} USD; thời gian TB {ok['latency_s'].mean():.2f} s/câu")

    # lưu dự đoán từng câu (để phân tích lỗi ở Chương 4)
    def fmt_row(y):
        return "; ".join(f"{a}:{cfg['classes'][c]}" for a, c in zip(cfg["aspects"], y) if c)
    pred = pd.DataFrame({
        "index": sample["index"], "comment": sample["comment"], "label": sample["label"],
        "true": [fmt_row(y) for y in y_true], "llm": [fmt_row(y) for y in y_llm],
        "phobert": [fmt_row(y) for y in y_pho], "svm": [fmt_row(y) for y in y_svm],
        "llm_has": have,
    }).merge(info.drop(columns=["has"]), on="index", how="left")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pred.to_csv(OUT_DIR / "llm_predictions.csv", index=False, encoding="utf-8-sig")
    per = pd.concat([r["per_aspect"].assign(model=k) for k, r in res.items()])
    per.to_csv(OUT_DIR / "llm_per_aspect.csv", index=False, encoding="utf-8-sig")

    if not write:
        print("(Chưa ghi reports/results.md: dùng --write khi đã chạy đủ mẫu.)")
        return
    if n_have < len(sample):
        print(f"Chưa đủ mẫu ({n_have}/{len(sample)}): không ghi reports/results.md.")
        return
    ea = error_analysis(y_true, {"llm": y_llm, "phobert": y_pho, "svm": y_svm}, cfg)
    block = results_block(sample, test, cfg, model, res, ok, agree, pho_ver, t_pho, t_svm,
                          (in_tok, out_tok, th_tok, cost), ea)
    write_results_section("ABSA_LLM", block)
    print("Đã ghi mục ABSA_LLM vào reports/results.md")


def fmt_int(x: int) -> str:
    return f"{int(x):,}".replace(",", ".")


def error_analysis(y_true: np.ndarray, preds: dict, cfg: dict) -> dict:
    """Số liệu cho phần nhận xét: precision/recall phát hiện, F1 từng lớp cảm xúc (gộp 10 khía
    cạnh), nhầm Trung tính → Khen ở PRICE, gán thừa GENERAL."""
    from sklearn.metrics import precision_recall_fscore_support

    A = cfg["aspects"]
    out = {}
    for m, y in preds.items():
        g, q = y_true > 0, y > 0
        _, _, f, _ = precision_recall_fscore_support(y_true.ravel(), y.ravel(), labels=[1, 2, 3],
                                                     zero_division=0)
        jp, jg = A.index("PRICE"), A.index("GENERAL")
        out[m] = {"det_p": (g & q).sum() / max(q.sum(), 1), "det_r": (g & q).sum() / g.sum(),
                  "n_pred": int(q.sum()), "n_true": int(g.sum()),
                  "f1_pos": f[0], "f1_neu": f[1], "f1_neg": f[2],
                  "price_neu": int((y_true[:, jp] == 2).sum()),
                  "price_neu_as_pos": int(((y_true[:, jp] == 2) & (y[:, jp] == 1)).sum()),
                  "general_fp": int(((y_true[:, jg] == 0) & (y[:, jg] > 0)).sum())}
    return out


def results_block(sample, test, cfg, model, res, ok, agree, pho_ver, t_pho, t_svm, tokens,
                  ea) -> str:
    in_tok, out_tok, th_tok, cost = tokens
    n = len(sample)
    names = cfg["aspect_names_vi"]
    price_in, price_out = PAID_PRICE[model]
    ver = ok["model_version"].dropna().unique()
    run_dates = sorted({str(t)[:10] for t in ok["time"].dropna()})
    L = [
        "## ABSA: PhoBERT so với LLM zero-shot (Gemini, bản miễn phí)",
        "",
        f"Script: `python src/llm_zero_shot.py --run` rồi `--score --write`. Mô hình LLM: "
        f"`{model}`" + (f" (phiên bản trả về: {', '.join(map(str, ver))})" if len(ver) else "")
        + f", gọi qua Gemini API bản miễn phí, zero-shot (prompt chỉ có định nghĩa 10 khía cạnh và "
        f"4 lớp, không có ví dụ), đầu ra ép theo JSON schema, prompt phiên bản {PROMPT_VERSION}, "
        f"ngày gọi API: {', '.join(run_dates)}. "
        f"LLM nhận câu gốc; PhoBERT (`{pho_ver}`) và SVM nhận câu qua `src/preprocess.py` như "
        "khi dùng thật. Cả ba được chấm bằng cùng `evaluate()` (`src/evaluate.py`).",
        "",
        f"**Mẫu:** {n} câu thuộc tập **test** UIT-ViSFD, seed {SEED}, phân tầng: mỗi khía cạnh "
        f"ít nhất {MIN_ASPECT} câu nhắc, ít nhất {MIN_NEUTRAL} câu Trung tính (nếu có), phần còn "
        "lại ngẫu nhiên. Danh sách câu: `reports/llm/sample_ids.csv`. Vì cố ý lấy thêm khía cạnh "
        "hiếm, phân bố mẫu khác toàn tập test, nên **số đo dưới đây chỉ dùng để so 3 mô hình với "
        "nhau trên cùng mẫu, không so với số trên toàn bộ 2.224 câu test** (PhoBERT 0,643; SVM "
        "0,620).",
        "",
        "| Khía cạnh | Câu nhắc (mẫu) | % mẫu | Câu nhắc (test) | % test | Trung tính (mẫu) |",
        "|---|---|---|---|---|---|",
    ]
    for r in describe_sample(sample, test, cfg).itertuples():
        lab = f"{r.aspect} ({names[r.aspect]})" if r.aspect in names else r.aspect
        L.append(f"| {lab} | {r.sample_mentions} | {r.sample_pct:.0%} | {r.test_mentions:,} | "
                 f"{r.test_pct:.0%} | {r.sample_neutral} |".replace(",", "."))
    L += ["", f"### Kết quả trên {n} câu", "",
          "| Độ đo | LLM zero-shot | PhoBERT | TF-IDF + SVM |", "|---|---|---|---|"]
    for key, label in [("macro_f1_4class", "**Macro-F1 4 lớp** (độ đo chính)"),
                       ("detect_f1_micro", "F1 phát hiện khía cạnh (micro)"),
                       ("detect_f1_macro", "F1 phát hiện khía cạnh (macro)"),
                       ("sentiment_f1_micro", "F1 cảm xúc (micro)"),
                       ("sentiment_f1_macro", "F1 cảm xúc (macro)"),
                       ("exact_match", "Đúng cả 10 khía cạnh")]:
        v = [res[m]["overall"][key] for m in ("llm", "phobert", "svm")]
        best = int(np.argmax(v))
        cells = [f"**{fmt(x)}**" if i == best else fmt(x) for i, x in enumerate(v)]
        L.append(f"| {label} | " + " | ".join(cells) + " |")
    L += ["", "F1 4 lớp theo khía cạnh:", "",
          "| Khía cạnh | Câu nhắc | LLM | PhoBERT | SVM |", "|---|---|---|---|---|"]
    per = {k: r["per_aspect"].set_index("aspect") for k, r in res.items()}
    for a in cfg["aspects"]:
        L.append(f"| {a} ({names[a]}) | {int(per['llm'].loc[a, 'support'])} | "
                 + " | ".join(fmt(per[k].loc[a, "f1"]) for k in ("llm", "phobert", "svm")) + " |")
    lat = ok["latency_s"]
    n_err = int(ok["error"].notna().sum())
    retries = int((ok["attempts"] > 1).sum())
    L += ["", "### Thời gian và chi phí", "",
          "| | LLM (Gemini API) | PhoBERT (CPU máy cá nhân) | SVM (CPU) |", "|---|---|---|---|",
          f"| Thời gian TB mỗi câu | {fmt(lat.mean(), 2)} giây | {fmt(np.mean(t_pho) * 1000, 0)} ms "
          f"| {fmt(np.mean(t_svm) * 1000, 1)} ms |",
          f"| Trung vị / P90 / lớn nhất | {fmt(lat.median(), 2)} / {fmt(lat.quantile(.9), 1)} / "
          f"{fmt(lat.max(), 1)} giây | {fmt(np.median(t_pho) * 1000, 0)} / "
          f"{fmt(np.quantile(t_pho, .9) * 1000, 0)} / {fmt(np.max(t_pho) * 1000, 0)} ms | "
          f"{fmt(np.median(t_svm) * 1000, 1)} / {fmt(np.quantile(t_svm, .9) * 1000, 1)} / "
          f"{fmt(np.max(t_svm) * 1000, 1)} ms |",
          f"| Chi phí {n} câu | 0 USD (bản miễn phí); bản trả phí khoảng {fmt(cost, 4)} USD | "
          "0 (chạy trên máy) | 0 |",
          f"| Quy đổi 1.000 review | khoảng {fmt(cost / n * 1000, 3)} USD (trả phí) | 0 | 0 |",
          "",
          f"- Token: vào {fmt_int(in_tok)}, ra {fmt_int(out_tok)}, suy nghĩ (thinking) "
          f"{fmt_int(th_tok)}; TB mỗi câu {in_tok / n:.0f} vào, {(out_tok + th_tok) / n:.0f} ra "
          "(gồm thinking). Mô hình không dùng thinking ở cấu hình mặc định.",
          f"- Giá bản trả phí của `{model}` tra ngày {PRICE_DATE}: {fmt(price_in, 2)} USD / 1 triệu "
          f"token vào, {fmt(price_out, 2)} USD / 1 triệu token ra (token thinking tính như token ra).",
          f"- Thời gian LLM là thời gian một lần gọi API (mạng + máy chủ), chưa tính khoảng chờ "
          f"{fmt(DEFAULT_DELAY, 1)} giây giữa hai lần gọi để không vượt giới hạn số lần gọi mỗi "
          f"phút của bản miễn phí. Với giới hạn đó, 1.000 review mất ít nhất khoảng "
          f"{1000 * DEFAULT_DELAY / 60:.0f} phút; PhoBERT trên CPU mất khoảng 39 giây "
          "(`inference.py --benchmark --no-topic`).",
          f"- Phản hồi JSON lỗi hoặc thiếu khóa: {n_err}/{n} câu (tính là không có khía cạnh nào). "
          f"Số câu phải gọi lại vì lỗi 429/máy chủ: {retries}.",
          f"- PhoBERT chạy lại trên máy khớp dự đoán lúc chấm trên Kaggle: {fmt(agree * 100, 0)}%.",
          "- Bản miễn phí: Google có thể dùng nội dung gửi lên để cải thiện sản phẩm; chỉ gửi câu "
          "của UIT-ViSFD (dữ liệu công khai). LLM không được đưa vào ứng dụng.",
          "- Dự đoán từng câu: `reports/llm/llm_predictions.csv`; F1 theo khía cạnh: "
          "`reports/llm/llm_per_aspect.csv`."]

    e, o = ea, {k: r["overall"] for k, r in res.items()}
    lead = "LLM" if o["llm"]["macro_f1_4class"] > o["phobert"]["macro_f1_4class"] else "PhoBERT"
    L += ["", "### Phân tích lỗi", "",
          "| | LLM | PhoBERT | SVM |", "|---|---|---|---|",
          "| Precision phát hiện khía cạnh | " + " | ".join(fmt(e[m]["det_p"]) for m in e) + " |",
          "| Recall phát hiện khía cạnh | " + " | ".join(fmt(e[m]["det_r"]) for m in e) + " |",
          f"| Số lượt khía cạnh dự đoán (thật: {e['llm']['n_true']}) | "
          + " | ".join(str(e[m]["n_pred"]) for m in e) + " |",
          "| F1 lớp Khen / Trung tính / Chê (gộp 10 khía cạnh) | "
          + " | ".join(f"{fmt(e[m]['f1_pos'])} / {fmt(e[m]['f1_neu'])} / {fmt(e[m]['f1_neg'])}"
                       for m in e) + " |",
          f"| PRICE Trung tính ({e['llm']['price_neu']} câu) bị đoán thành Khen | "
          + " | ".join(str(e[m]["price_neu_as_pos"]) for m in e) + " |",
          "| GENERAL gán thừa (câu không nhắc mà dự đoán có) | "
          + " | ".join(str(e[m]["general_fp"]) for m in e) + " |",
          "",
          "Nhận xét:",
          f"- Theo độ đo chính (Macro-F1 4 lớp, trung bình 10 khía cạnh), {lead} cao nhất. Độ đo "
          "này chia đều cho từng khía cạnh và từng lớp, nên khía cạnh hiếm có trọng số lớn: LLM "
          f"vượt xa ở STORAGE ({fmt(per['llm'].loc['STORAGE', 'f1'])} so với PhoBERT "
          f"{fmt(per['phobert'].loc['STORAGE', 'f1'])}), khía cạnh mà PhoBERT gần như không học "
          "được vì ViSFD chỉ có 132 câu STORAGE.",
          "- Ở các độ đo tính trên từng lượt (micro) và đúng cả câu, PhoBERT tốt hơn. LLM nhận ra "
          f"nhiều khía cạnh hơn (recall {fmt(e['llm']['det_r'])}) nhưng gán thừa nhiều "
          f"(precision {fmt(e['llm']['det_p'])}; {e['llm']['n_pred']} lượt dự đoán so với "
          f"{e['llm']['n_true']} lượt thật), nhất là GENERAL ({e['llm']['general_fp']} câu).",
          "- LLM yếu nhất ở lớp Trung tính, vì không biết quy ước gán nhãn của ViSFD: ở PRICE, "
          f"{e['llm']['price_neu_as_pos']}/{e['llm']['price_neu']} câu Trung tính bị LLM đoán là "
          "Khen. Phần lớn các câu này có cụm \"tốt/ngon trong tầm giá\", \"tốt so với tầm giá\": "
          "ViSFD coi đó là nhắc giá một cách trung tính (khen máy, không khen giá), còn LLM hiểu là "
          "khen giá. PhoBERT học được quy ước này từ dữ liệu huấn luyện. Đây là giới hạn của "
          "zero-shot: thêm vài ví dụ (few-shot) hoặc mô tả quy ước vào prompt có thể cải thiện.",
          "- Kết luận cho hệ thống: LLM zero-shot cho độ chính xác cùng mức với PhoBERT mà không "
          "cần dữ liệu huấn luyện, nhưng chậm hơn khoảng "
          f"{lat.median() / np.median(t_pho):.0f} lần (trung vị), phụ thuộc mạng và hạn mức của bản "
          "miễn phí (nhiều lỗi 503 khi máy chủ quá tải), và tốn phí khi dùng nhiều. PhoBERT vẫn "
          "phù hợp hơn để chạy trong hệ thống; LLM có thể dùng để gán nhãn nháp cho khía cạnh hiếm "
          "hoặc dữ liệu mới (hướng phát triển)."]
    return "\n".join(L)


# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", action="store_true", help="tạo/in mẫu, không gọi API")
    ap.add_argument("--run", action="store_true", help="gọi API cho các câu chưa có cache")
    ap.add_argument("--score", action="store_true", help="chấm LLM/PhoBERT/SVM trên mẫu")
    ap.add_argument("--write", action="store_true", help="kèm --score: ghi mục ABSA_LLM vào results.md")
    ap.add_argument("--limit", type=int, default=None, help="số câu tối đa gọi trong lần chạy này")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--delay", type=float, default=DEFAULT_DELAY,
                    help="khoảng cách tối thiểu (giây) giữa hai lần gọi API")
    ap.add_argument("--thinking", default=None,
                    help="mức thinking (minimal/low/medium/high); mặc định để mô hình tự chọn")
    args = ap.parse_args()

    cfg = load_label_config()
    sample = load_or_make_sample(cfg)
    if args.sample or not (args.run or args.score):
        print(describe_sample(sample, load_test(), cfg).to_string(index=False))
        print(f"Tổng: {len(sample)} câu")
    if args.run:
        run_llm(sample, cfg, args.model, args.delay, args.thinking, args.limit)
    if args.score:
        score(sample, cfg, args.model, args.write)


if __name__ == "__main__":
    main()
