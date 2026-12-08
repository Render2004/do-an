"""
Kiểm thử src/llm_zero_shot.py KHÔNG gọi API (phản hồi giả): đọc JSON, đổi sang vector 0–3,
schema, chọn mẫu cố định theo seed, đọc cache, chấm bằng evaluate().

    python tests/test_llm_zero_shot.py      → in "KẾT QUẢ: ĐẠT" nếu mọi ca đều đạt
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import llm_zero_shot as L  # noqa: E402
from evaluate import encode_labels, evaluate, load_label_config  # noqa: E402

cfg = load_label_config()
A = cfg["aspects"]
results = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append(ok)
    print(f"[{'ĐẠT' if ok else 'LỖI'}] {name}" + (f" — {detail}" if detail and not ok else ""))


def full(**kw) -> str:
    d = {a: "none" for a in A}
    d.update(kw)
    return json.dumps(d)


# 1. Đọc phản hồi
y, err = L.parse_response(full(BATTERY="positive", CAMERA="negative", PRICE="neutral"), cfg)
check("JSON hợp lệ → vector đúng thứ tự label_config",
      err is None and y.tolist() == [0, 3, 0, 1, 0, 0, 0, 2, 0, 0], f"{y}, {err}")
y, err = L.parse_response("```json\n" + full(GENERAL="Positive") + "\n```", cfg)
check("JSON bọc ```json``` và chữ hoa vẫn đọc được", err is None and y[A.index("GENERAL")] == 1)
y, err = L.parse_response(full(**{"SER&ACC": "negative"}), cfg)
check("Khóa SER&ACC", err is None and y[A.index("SER&ACC")] == 3)
y, err = L.parse_response('{"SCREEN": "positive"}', cfg)
check("Thiếu khóa → lỗi missing, vector 0", err.startswith("missing") and y.sum() == 0)
y, err = L.parse_response(full(SCREEN="good"), cfg)
check("Nhãn lạ → lỗi bad_label, vector 0", err.startswith("bad_label") and y.sum() == 0)
for bad in [None, "", "không phải JSON", "[1, 2]"]:
    y, err = L.parse_response(bad, cfg)
    check(f"Phản hồi hỏng {bad!r} → có lỗi, vector 0", err is not None and y.sum() == 0)

# 2. Schema và prompt
sch = L.response_schema(cfg)
check("Schema có đủ 10 khóa, bắt buộc, enum 4 lớp",
      list(sch["properties"]) == A and sch["required"] == A
      and all(p["enum"] == cfg["classes"] for p in sch["properties"].values()))
sp = L.system_prompt(cfg)
check("Prompt nhắc đủ 10 khía cạnh và 4 nhãn, không có ví dụ gán nhãn (zero-shot)",
      all(a in sp for a in A) and all(c in sp for c in cfg["classes"]) and "#Positive" not in sp)

# 3. Mẫu cố định theo seed
test = L.load_test()
s1, s2 = L.make_sample(test, cfg), L.make_sample(test, cfg)
check("Chọn mẫu lặp lại được (cùng seed → cùng câu)", s1["index"].tolist() == s2["index"].tolist())
check("Mẫu đúng 200 câu, không trùng, đều thuộc test",
      len(s1) == 200 and s1["index"].is_unique and set(s1["split"]) == {"test"})
Ys = encode_labels(s1["label"], cfg)
check("Mỗi khía cạnh ≥ 15 câu nhắc trong mẫu", bool(((Ys > 0).sum(0) >= 15).all()),
      str((Ys > 0).sum(0)))
saved = L.load_or_make_sample(cfg)
check("reports/llm/sample_ids.csv khớp mẫu tạo lại", saved["index"].tolist() == s1["index"].tolist())

# 4. Đọc cache giả + chấm điểm
with tempfile.TemporaryDirectory() as tmp:
    L.CACHE_ROOT = Path(tmp)
    model = "fake-model"
    sub = s1.head(6)
    L.cache_dir(model).mkdir(parents=True)
    for k, r in enumerate(sub.itertuples()):
        y_true = encode_labels([r.label], cfg)[0]
        obj = {a: cfg["classes"][c] for a, c in zip(A, y_true)}
        raw = json.dumps(obj) if k < 5 else "hỏng"           # câu thứ 6 trả JSON lỗi
        rec = {"prompt_version": L.PROMPT_VERSION, "raw_text": raw, "latency_s": 1.0,
               "attempts": 1, "usage": {"prompt": 500, "output": 60, "thoughts": 0},
               "time": "2026-12-08T10:00:00"}
        L.cache_path(model, r.index).write_text(json.dumps(rec), encoding="utf-8")
    stale = {"prompt_version": "0.0", "raw_text": full()}
    L.cache_path(model, s1["index"].iloc[10]).write_text(json.dumps(stale), encoding="utf-8")
    Y, info = L.llm_predictions(s1, cfg, model)
    check("Cache: 6 câu có kết quả, cache khác phiên bản prompt bị bỏ qua",
          int(info["has"].sum()) == 6)
    check("Cache: đếm được 1 câu JSON lỗi", int(info["error"].notna().sum()) == 1)
    yt = encode_labels(sub["label"], cfg)
    res = evaluate(yt[:5], Y[:5], cfg)
    check("5 câu dự đoán đúng hết → đúng cả 10 khía cạnh = 1", res["overall"]["exact_match"] == 1.0)

# 5. Hàm đọc lỗi 429
class FakeErr:
    details = {"error": {"details": [
        {"@type": "type.googleapis.com/google.rpc.QuotaFailure",
         "violations": [{"quotaId": "GenerateRequestsPerMinutePerProjectPerModel-FreeTier",
                         "quotaValue": "15"}]},
        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "37s"}]}}


delay, quotas = L._retry_info(FakeErr())
check("Đọc retryDelay và hạn mức từ lỗi 429", delay == 37.0 and quotas[0]["quotaValue"] == "15")

print(f"\n{sum(results)}/{len(results)} ca đạt")
print("KẾT QUẢ: ĐẠT" if all(results) else "KẾT QUẢ: LỖI")
sys.exit(0 if all(results) else 1)
