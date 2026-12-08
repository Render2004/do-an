"""
Kiểm thử cải tiến (b): tải mô hình và dữ liệu mẫu từ Hugging Face Hub cho bản triển khai (src/remote_assets.py).

    python tests/test_remote_assets.py            # không cần mạng: logic bật/tắt, file thiếu, tải giả
    python tests/test_remote_assets.py --online   # thêm: chép code (không có data/, models/) ra thư mục tạm,
                                                  #   tải thật từ HF_ASSET_REPO (mặc định Rustle04/do-an-demo-assets,
                                                  #   token HF_TOKEN trong .env), so mã băm với máy local, rồi
                                                  #   chạy các trang bằng AppTest với REMOTE_ASSETS=1
In "KẾT QUẢ: ĐẠT" nếu mọi ca đều đạt.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import remote_assets as R  # noqa: E402

DEFAULT_REPO = "Rustle04/do-an-demo-assets"
ENV_KEYS = ("REMOTE_ASSETS", "HF_ASSET_REPO", "HF_ASSET_REVISION", "HF_TOKEN")
results = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append(bool(ok))
    print(f"[{'ĐẠT' if ok else 'LỖI'}] {name}" + (f" — {detail}" if detail and not ok else ""))


def clear_env():
    for k in ENV_KEYS:
        os.environ.pop(k, None)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ----------------------------------------------------------------------
# 1. Không cần mạng
# ----------------------------------------------------------------------
import huggingface_hub  # noqa: E402

ORIG_DOWNLOAD = huggingface_hub.snapshot_download
calls = []


def fake_download(**kw):
    calls.append(kw)
    root = Path(kw["local_dir"])
    for p in R.REQUIRED:
        (root / p).parent.mkdir(parents=True, exist_ok=True)
        (root / p).write_bytes(b"x")


def failing_download(**kw):
    raise AssertionError("không được gọi tải về")


clear_env()
huggingface_hub.snapshot_download = failing_download
check("Máy local (không đặt REMOTE_ASSETS): không bật, không tải", not R.enabled() and R.ensure_assets() == [])
check("Máy local đủ mọi file bắt buộc", R.missing() == [], str(R.missing()))
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    check("Thư mục trống: thiếu đủ 8 file", R.missing(tmp) == R.REQUIRED)
    os.environ["REMOTE_ASSETS"] = "1"
    try:
        R.ensure_assets(tmp)
        check("REMOTE_ASSETS=1 thiếu HF_ASSET_REPO → báo lỗi", False)
    except RuntimeError as e:
        check("REMOTE_ASSETS=1 thiếu HF_ASSET_REPO → báo lỗi", "HF_ASSET_REPO" in str(e))
    os.environ["HF_ASSET_REPO"] = "ai-do/repo"
    os.environ["HF_TOKEN"] = "token-gia"
    huggingface_hub.snapshot_download = fake_download
    got = R.ensure_assets(tmp)
    kw = calls[0] if calls else {}
    check("Tải giả: tải đúng repo, token, chỉ models/ và data/",
          got == R.REQUIRED and kw.get("repo_id") == "ai-do/repo" and kw.get("token") == "token-gia"
          and kw.get("allow_patterns") == R.ALLOW_PATTERNS and Path(kw.get("local_dir")) == tmp)
    check("Gọi lần hai khi đã đủ file: không tải lại", R.ensure_assets(tmp) == [] and len(calls) == 1)
    (tmp / "data" / "app.db").unlink()
    huggingface_hub.snapshot_download = lambda **kw: None          # repo thiếu file
    try:
        R.ensure_assets(tmp)
        check("Repo thiếu file → báo lỗi rõ ràng", False)
    except RuntimeError as e:
        check("Repo thiếu file → báo lỗi rõ ràng", "data/app.db" in str(e))
clear_env()


# ----------------------------------------------------------------------
# 2. Có mạng: tải thật vào một bản sao code chưa có data/, models/
# ----------------------------------------------------------------------
APPTEST = r'''
import sys
from streamlit.testing.v1 import AppTest
root = sys.argv[1]
bad = []
def run(rel, tag, act=None):
    at = AppTest.from_file(f"{root}/{rel}", default_timeout=600).run()
    if act: act(at)
    ex = [e.value for e in at.exception]
    infos = [i.value for i in at.sidebar.info] if hasattr(at, "sidebar") else []
    print(f"{tag}: exceptions={ex} demo_note={any('Bản demo' in v for v in infos)}")
    if ex: bad.append(tag)
    return at
h = run("app/Home.py", "Trang chủ")
print("  chỉ số:", [(m.label, m.value) for m in h.metric])
def quick(at):
    at.button[0].click().run(); at.button[-1].click().run()
    import re
    cards = [re.findall(r'600">([^<]+)</div><div[^>]*>([^<]+)</div>', m.value) for m in at.markdown if "độ tin cậy" in m.value]
    print("  thẻ khía cạnh:", cards)
    if not any(cards): bad.append("không có thẻ khía cạnh")
run("app/pages/1_Phan_tich_nhanh.py", "Phân tích nhanh", quick)
run("app/pages/3_Dashboard.py", "Dashboard")
run("app/pages/4_So_sanh.py", "So sánh")
run("app/pages/2_Tai_du_lieu.py", "Tải dữ liệu")
print("APPTEST_OK" if not bad else f"APPTEST_LOI {bad}")
'''


def online():
    from dotenv import dotenv_values
    env_file = dotenv_values(ROOT / ".env")
    repo = os.environ.get("HF_ASSET_REPO") or DEFAULT_REPO
    token = env_file.get("HF_TOKEN")
    if not token:
        check("Có HF_TOKEN trong .env", False)
        return
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.split()
    tmp = Path(tempfile.mkdtemp(prefix="deploy_sim_"))
    try:
        for f in files:
            if (ROOT / f).is_file():
                (tmp / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / f, tmp / f)
        check("Bản sao code không có models/, data/ (giống máy chủ)",
              not (tmp / "models").exists() and not (tmp / "data").exists())

        huggingface_hub.snapshot_download = ORIG_DOWNLOAD
        os.environ.update(REMOTE_ASSETS="1", HF_ASSET_REPO=repo, HF_TOKEN=token)
        import time
        t0 = time.perf_counter()
        got = R.ensure_assets(tmp)
        print(f"  tải {len(got)} file bắt buộc (cả thư mục) trong {time.perf_counter() - t0:.0f} giây")
        check("Tải thật từ Hub: đủ file bắt buộc", R.missing(tmp) == [])
        bad = []
        for d in ["models/phobert-absa", "models/bertopic"]:
            for p in (ROOT / d).rglob("*"):
                if p.is_file():
                    q = tmp / p.relative_to(ROOT)
                    if not q.exists() or sha256(p) != sha256(q):
                        bad.append(p.relative_to(ROOT).as_posix())
        lc = "data/external/label_config.json"
        if sha256(ROOT / lc) != sha256(tmp / lc):
            bad.append(lc)
        check("Mô hình tải về khớp mã băm với máy local", not bad, str(bad))
        sys.path.insert(0, str(tmp / "src"))
        import db
        conn = db.connect(tmp / "data" / "app.db")
        s = db.stats(conn)
        conn.close()
        check("CSDL tải về chỉ có dữ liệu mẫu (3.522 review, 82 sản phẩm)",
              s["sources"] == {"tgdd_mau": 3522} and s["products"] == 82, str(s))

        # Xóa bớt để chính app/common.py phải tự tải lại khi mở trang (giống lần đầu trên máy chủ)
        (tmp / "data" / "app.db").unlink()
        (tmp / "models" / "bertopic" / "meta.json").unlink()
        script = tmp / "_apptest_remote.py"
        script.write_text(APPTEST, encoding="utf-8")
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        env.pop("ABSA_MOCK", None)
        out = subprocess.run([sys.executable, str(script), tmp.as_posix()], cwd=tmp, env=env,
                             capture_output=True, text=True, encoding="utf-8", timeout=1200)
        print(out.stdout.strip())
        check("Các trang chạy bằng mô hình tải từ Hub (REMOTE_ASSETS=1), có dòng 'Bản demo'",
              "APPTEST_OK" in out.stdout and "demo_note=True" in out.stdout,
              out.stderr[-1500:])
        check("Mở trang khi thiếu file: app/common.py tự tải lại", R.missing(tmp) == [])
    finally:
        clear_env()
        shutil.rmtree(tmp, ignore_errors=True)


if "--online" in sys.argv:
    online()

print(f"\n{sum(results)}/{len(results)} ca đạt")
print("KẾT QUẢ: ĐẠT" if all(results) else "KẾT QUẢ: LỖI")
sys.exit(0 if all(results) else 1)
