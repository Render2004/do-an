"""
preprocess.py — Tiền xử lý văn bản review tiếng Việt, DÙNG CHUNG cho mọi nơi:
huấn luyện trên Kaggle, mô hình chủ đề, baseline SVM, và hệ thống Streamlit.

Không viết lại bước tiền xử lý ở chỗ khác: lệch tiền xử lý giữa lúc huấn luyện và lúc
dự đoán thì mô hình vẫn chạy nhưng kết quả sai mà không báo lỗi.
Chỉ phụ thuộc thư viện chuẩn + underthesea. Trên Kaggle phải cài đúng phiên bản
underthesea ghi trong requirements.txt (hiện là 9.5.0).

Các hàm chính:
    clean_text(text)        chuẩn hóa: Unicode, dấu thanh, chữ thường, bỏ URL/email/SĐT/emoji,
                            rút gọn ký tự lặp, thay teencode. Chưa tách từ.
    preprocess(text)        clean_text + tách từ underthesea  →  đầu vào PhoBERT
                            ví dụ: "Màn hình đẹp, pin trâu ko lag" → "màn_hình đẹp , pin trâu không lag"
    preprocess_classic(t)   như preprocess nhưng bỏ dấu câu      →  TF-IDF + SVM
    preprocess_topic(t)     như classic, bỏ thêm stopword, số     →  LDA / từ khóa chủ đề
    classic_from_seg(s), topic_from_seg(s)
                            như hai hàm trên nhưng nhận sẵn kết quả preprocess() (khỏi tách từ lại)

Chạy cho cả file:
    python src/preprocess.py --input data/processed/reviews_analysis.csv \
                             --output data/processed/reviews_preprocessed.csv
Xem ví dụ:
    python src/preprocess.py --demo
"""
import argparse
import re
import time
import unicodedata
from pathlib import Path

from underthesea import word_tokenize
# Dùng hàm chuẩn hóa dấu thanh theo từng từ thay cho underthesea.text_normalize, vì text_normalize
# tự tách token và cắt "200k" thành "200 k" (sau đó "k" bị hiểu là teencode "không").
from underthesea.pipeline.text_normalize import token_normalize
from underthesea.pipeline.text_normalize.character_normalize import character_normalize

# Tăng số này mỗi khi đổi quy tắc tiền xử lý, và ghi kèm vào cấu hình mô hình đã huấn luyện
PREPROCESS_VERSION = "1.0"

# ---------------------------------------------------------------------------
# Teencode / viết tắt. Chỉ thay khi đứng thành một từ riêng (không thay "1k", "4g", "ip15").
# Danh sách lấy từ tần suất thực tế trong review TGDĐ; các từ quá mơ hồ bị loại có chủ đích:
#   ch (chưa/chị/chuyện), nc (nước/nói chuyện), t, m, mh (mình/màn hình), c (chị/type c), pk.
# ---------------------------------------------------------------------------
TEENCODE = {
    # phủ định
    "ko": "không", "k": "không", "kh": "không", "khg": "không", "kg": "không",
    "hk": "không", "hok": "không", "hong": "không", "khong": "không",
    # được
    "dc": "được", "đc": "được", "dk": "được", "đk": "được", "duoc": "được", "đx": "được",
    # đại từ, người
    "e": "em", "mk": "mình", "mik": "mình", "mjh": "mình", "mn": "mọi người",
    "mng": "mọi người", "ae": "anh em", "ng": "người", "ngta": "người ta",
    # từ thông dụng
    "vs": "với", "r": "rồi", "v": "vậy", "z": "vậy", "j": "gì", "lun": "luôn",
    "nge": "nghe", "ntn": "như thế nào", "trc": "trước", "ms": "mới", "h": "giờ",
    "ak": "à", "ah": "à", "nhiu": "nhiều", "thui": "thôi", "lum": "lắm",
    "cx": "cũng", "cg": "cũng", "siu": "siêu", "nhah": "nhanh", "bik": "biết",
    "nhg": "nhưng", "nhưg": "nhưng", "đag": "đang", "dag": "đang", "fai": "phải",
    "thik": "thích", "mún": "muốn", "wa": "quá", "qa": "quá", "iu": "yêu",
    "bt": "bình thường", "bth": "bình thường", "tg": "thời gian",
    "oke": "ok", "oki": "ok", "okie": "ok", "okela": "ok", "okla": "ok",
    "tks": "cảm ơn", "thanks": "cảm ơn", "thank": "cảm ơn",
    # mua bán, sản phẩm
    "sp": "sản phẩm", "nv": "nhân viên", "bh": "bảo hành", "cskh": "chăm sóc khách hàng",
    "sd": "sử dụng", "ktra": "kiểm tra", "kt": "kiểm tra", "cty": "công ty",
    "sdt": "số điện thoại", "tr": "triệu", "onl": "online", "ad": "admin",
    "dt": "điện thoại", "đt": "điện thoại", "dth": "điện thoại", "đth": "điện thoại",
    "ip": "iphone", "ss": "samsung", "prm": "pro max", "fb": "facebook", "wed": "web",
    "tgdđ": "tgdd",
}
_TEENCODE_RE = re.compile(
    r"(?<!\w)(" + "|".join(sorted(map(re.escape, TEENCODE), key=len, reverse=True)) + r")(?!\w)"
)

# Stopword cho mô hình chủ đề (dạng đã tách từ, có dấu "_"). KHÔNG dùng cho ABSA:
# các từ phủ định, mức độ ("không", "rất", "quá") mang thông tin cảm xúc.
STOPWORDS_TOPIC = set("""
à ạ ai anh bị bởi các cái cần càng chỉ chiếc cho chứ chưa có có_thể cũng của cùng
cứ đã đang để đây đến đều điều do đó được gì hay hoặc hơn họ khi không là lại lên
lúc mà mấy mình mới một nào này nên nếu nhé nha nhỉ như những nó nữa ơi ở ra rằng
rất rồi sau sẽ so tại thì thôi theo thế trên trong từ và vào vẫn vậy vì với
xong em chị bạn tôi tớ mọi_người admin shop nhưng nhưng_mà tuy_nhiên
nói_chung thật thực_sự khá hơi quá lắm cực_kỳ nhất luôn còn thêm đi tới
ok một_số hai ba mỗi mọi cả chúng_tôi chúng_ta người bây_giờ giờ hôm nay
""".split())

_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_EMAIL_RE = re.compile(r"\S+@\S+\.\S+")
_PHONE_RE = re.compile(r"(?<!\d)(?:\+?84|0)\d{9,10}(?!\d)")
_HTML_RE = re.compile(r"<[^>]+>")
# Giữ chữ (kể cả tiếng Việt), số, khoảng trắng và vài dấu câu; mọi thứ khác (emoji, ký hiệu) bỏ đi
_KEEP_RE = re.compile(r"[^\w\s.,!?%/:;()+\-]")
_REPEAT_LETTER_RE = re.compile(r"([^\W\d_])\1{2,}")  # "tốttttt" → "tốt"; không đụng vào số "5000"
_REPEAT_PUNCT_RE = re.compile(r"([.,!?])(?:\s*\1)+")  # "!!!" hoặc "! ! !" → "!"
_SPACE_RE = re.compile(r"\s+")
_WORD_RE = re.compile(r"\w+")
# Tách dấu câu thành token riêng, trừ khi nằm giữa hai chữ số ("12,5", "1.5", "16:30")
_PUNCT_SPLIT_RE = re.compile(r"(?<!\d)[.,:]|[.,:](?!\d)|[!?;()]")
_PUNCT_JOIN_RE = re.compile(r"(?<=[^\w\s])_|_(?=[^\w\s])")  # sửa "!_ok" do word_tokenize ghép nhầm
_PUNCT_TOKEN_RE = re.compile(r"^[^\w]+$")
_NUMBER_TOKEN_RE = re.compile(r"^[\d.,%/:]+$")


def clean_text(text) -> str:
    """Chuẩn hóa một review, chưa tách từ. Trả về chuỗi rỗng nếu không còn chữ nào."""
    if text is None or (isinstance(text, float) and text != text):  # None hoặc NaN
        return ""
    s = unicodedata.normalize("NFC", str(text))
    s = _HTML_RE.sub(" ", s)
    s = _URL_RE.sub(" ", s)
    s = _EMAIL_RE.sub(" ", s)
    s = _PHONE_RE.sub(" ", s)          # không giữ thông tin cá nhân
    s = _KEEP_RE.sub(" ", s)           # bỏ emoji, ký hiệu lạ
    s = _SPACE_RE.sub(" ", s).strip()
    if not s:
        return ""
    # Đặt dấu thanh thống nhất: "hoà" → "hòa", "lựơng" → "lượng", "Ð" → "Đ"
    s = character_normalize(s)
    s = _WORD_RE.sub(lambda m: token_normalize(m.group(), use_character_normalize=False), s)
    s = s.lower()
    s = _REPEAT_LETTER_RE.sub(r"\1", s)
    s = _TEENCODE_RE.sub(lambda m: TEENCODE[m.group(1)], s)
    s = _PUNCT_SPLIT_RE.sub(r" \g<0> ", s)
    s = _REPEAT_PUNCT_RE.sub(r"\1", s)
    return _SPACE_RE.sub(" ", s).strip()


def segment(text: str) -> str:
    """Tách từ bằng underthesea, từ ghép nối bằng '_' (dạng PhoBERT cần)."""
    if not text:
        return ""
    return _PUNCT_JOIN_RE.sub(" ", word_tokenize(text, format="text"))


def preprocess(text) -> str:
    """Đầu vào cho PhoBERT: chuẩn hóa + tách từ, giữ dấu câu."""
    return segment(clean_text(text))


def classic_from_seg(seg: str) -> str:
    """Từ kết quả preprocess() → preprocess_classic(), không phải tách từ lại."""
    return " ".join(t for t in seg.split() if not _PUNCT_TOKEN_RE.match(t))


def topic_from_seg(seg: str) -> str:
    """Từ kết quả preprocess() → preprocess_topic(), không phải tách từ lại."""
    return " ".join(t for t in seg.split()
                    if not (_PUNCT_TOKEN_RE.match(t) or _NUMBER_TOKEN_RE.match(t) or len(t) < 2)
                    and t not in STOPWORDS_TOPIC)


def preprocess_classic(text) -> str:
    """Đầu vào cho TF-IDF + SVM: như preprocess nhưng bỏ token chỉ gồm dấu câu."""
    return classic_from_seg(preprocess(text))


def preprocess_topic(text) -> str:
    """Đầu vào cho mô hình chủ đề: bỏ dấu câu, số, token 1 ký tự và stopword."""
    return topic_from_seg(preprocess(text))


def preprocess_file(input_path: Path, output_path: Path, text_col: str = "content") -> None:
    """Tiền xử lý cả file CSV, thêm 3 cột text_seg / text_classic / text_topic."""
    import pandas as pd  # chỉ cần khi chạy theo file

    df = pd.read_csv(input_path, encoding="utf-8-sig")
    start = time.perf_counter()
    df["text_seg"] = df[text_col].map(preprocess)
    df["text_classic"] = df["text_seg"].map(classic_from_seg)
    df["text_topic"] = df["text_seg"].map(topic_from_seg)
    elapsed = time.perf_counter() - start
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    n_empty = (df["text_topic"].str.len() == 0).sum()
    print(f"Tiền xử lý {len(df):,} review trong {elapsed:.1f} giây "
          f"({elapsed / len(df) * 1000:.1f} ms/review), phiên bản {PREPROCESS_VERSION}")
    print(f"Số từ trung bình: text_seg {df['text_seg'].str.split().str.len().mean():.1f}, "
          f"text_topic {df['text_topic'].str.split().str.len().mean():.1f}")
    print(f"Review rỗng sau khi bỏ stopword (text_topic): {n_empty}")
    print(f"Đã lưu: {output_path}")


DEMO = [
    "Màn hình đẹp, pin trâu ko lag. Giao hàng nhanhhhh!!!",
    "sp dc, nv tư vấn nhiệt tình 👍👍 nhưng bh hơi lâu",
    "Máy hoà mạng ok, chụp ảnh thì bt, dt nóng khi chơi game",
    "Đảm baỏ chất lựơng, liên hệ 0912345678 hoặc https://example.com",
    "😄😄😄",
    "",
    None,
]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, default=Path("data/processed/reviews_analysis.csv"))
    ap.add_argument("--output", type=Path, default=Path("data/processed/reviews_preprocessed.csv"))
    ap.add_argument("--text-col", default="content")
    ap.add_argument("--demo", action="store_true", help="in ví dụ thay vì xử lý file")
    a = ap.parse_args()
    if a.demo:
        for s in DEMO:
            print(f"{s!r}\n  seg   : {preprocess(s)!r}\n  topic : {preprocess_topic(s)!r}")
    else:
        preprocess_file(a.input, a.output, a.text_col)
