"""
data_stats.py — Thống kê mô tả bộ dữ liệu review tự thu thập (Thế Giới Di Động) cho mục
"Mô tả bộ dữ liệu" (Chương 4).

Đầu vào:  data/processed/reviews_analysis.csv (9.111 review sau làm sạch, tạo bằng src/clean_data.py)
Đầu ra:   reports/figures/thong_ke_du_lieu.png (200 dpi); mục DATA trong reports/results.md (các bước làm
          sạch theo data/processed/cleaning_log.csv, bảng thống kê theo ngành hàng)

Hình gồm 4 ô:
  (a) số review theo ngành hàng         (b) điện thoại: số review theo hãng
  (c) phân bố số sao theo ngành hàng    (d) độ dài review (số từ)

Màu: một màu (xanh) cho các biểu đồ độ lớn; số sao là thang có thứ tự nên dùng thang phân kỳ
đỏ (1–2 sao) → xám (3 sao) → xanh (4–5 sao), cùng chiều với màu chê / khen của hệ thống.

Chạy:  python src/data_stats.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from evaluate import write_results_section  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "reviews_analysis.csv"
CLEAN_LOG = ROOT / "data" / "processed" / "cleaning_log.csv"
OUT = ROOT / "reports" / "figures" / "thong_ke_du_lieu.png"

BLUE = "#257de0"
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
# 1★ … 5★: đỏ đậm, đỏ nhạt, xám, xanh nhạt, xanh đậm (chữ trắng trên màu đậm, chữ đen trên màu nhạt)
STAR_COLORS = ["#d9393a", "#f3a5a5", "#d6d6d6", "#9dc8f7", "#1b64be"]
STAR_TEXT = ["white", INK, INK, INK, "white"]
CATEGORY_VI = {"dien_thoai": "Điện thoại", "phu_kien": "Phụ kiện", "laptop": "Laptop"}
MAX_WORDS = 100          # ô (d): gộp review dài hơn vào cột cuối


def vn(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def style(ax, grid_axis="x"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK_2, labelsize=9)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def hbar(ax, labels, values, title, xlabel="Số review"):
    y = np.arange(len(values))[::-1]                      # lớn nhất ở trên
    ax.barh(y, values, color=BLUE, height=0.6)
    for yi, v in zip(y, values):
        ax.text(v, yi, f" {vn(v)}", va="center", fontsize=8.5, color=INK_2)
    ax.set_yticks(y, labels, fontsize=9, color=INK)
    ax.set_xlim(0, max(values) * 1.15)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: vn(v)))
    ax.set_xlabel(xlabel, fontsize=9, color=INK_2)
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    style(ax)


def results_markdown(df: pd.DataFrame, table: pd.DataFrame) -> str:
    """Mục "Dữ liệu" cho reports/results.md (số viết kiểu Việt Nam)."""
    def num(v, col):
        if isinstance(v, (int, np.integer)):
            return vn(v)
        return f"{v:.{2 if col == 'Sao TB' else 1}f}".replace(".", ",")

    lines = ["## Dữ liệu tự thu thập (Thế Giới Di Động)", "",
             "Nguồn: thegioididong.com (robots.txt cho phép trang sản phẩm, crawl-delay 5 giây). Làm sạch bằng "
             "`src/clean_data.py`; thống kê và hình bằng `src/data_stats.py`. Không có ngày đăng review "
             "(cột `scraped_at` là thời điểm crawl).", "", "### Các bước làm sạch", "",
             "| Bước | Số review còn lại | Bỏ đi |", "|---|---|---|"]
    if CLEAN_LOG.exists():
        log = pd.read_csv(CLEAN_LOG, encoding="utf-8-sig")
        prev = None
        for step, n in zip(log["buoc"], log["so_dong_con_lai"]):
            lines.append(f"| {step} | {vn(n)} | {'' if prev is None else vn(prev - n)} |")
            prev = n
    lines += ["", "### Thống kê theo ngành hàng (tập phân tích)", "",
              "| " + " | ".join(table.columns) + " |", "|" + "---|" * len(table.columns)]
    for _, r in table.iterrows():
        lines.append("| " + " | ".join(num(v, col) if isinstance(v, (int, float, np.number)) else str(v)
                                       for col, v in r.items()) + " |")
    ph = df[df["category"] == "dien_thoai"]
    lines += ["", f"Điện thoại ({vn(len(ph))} review, {ph['product_name'].nunique()} sản phẩm) theo hãng: "
              + ", ".join(f"{g} {vn(n)}" for g, n in ph["group"].value_counts().items()) + ".",
              "", f"Độ dài review: trung vị {df['n_words'].median():.0f} từ, 95% review không quá "
              f"{df['n_words'].quantile(0.95):.0f} từ, dài nhất {vn(df['n_words'].max())} từ; "
              f"{vn((df['n_words'] > MAX_WORDS).sum())} review dài hơn {MAX_WORDS} từ.",
              "", "Hình: `reports/figures/thong_ke_du_lieu.png`."]
    return "\n".join(lines)


def main():
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    order = df["category"].value_counts().index.tolist()          # phụ kiện, điện thoại, laptop

    # ---- Bảng thống kê (in ra để chép vào báo cáo)
    rows = []
    for c in order + ["__all__"]:
        d = df if c == "__all__" else df[df["category"] == c]
        rows.append({
            "Ngành hàng": "Tổng" if c == "__all__" else CATEGORY_VI[c],
            "Số review": len(d), "Số sản phẩm": d["product_name"].nunique(),
            "Số hãng/loại": d["group"].nunique(), "Sao TB": round(d["stars"].mean(), 2),
            "% 4–5 sao": round((d["stars"] >= 4).mean() * 100, 1),
            "% 1–2 sao": round((d["stars"] <= 2).mean() * 100, 1),
            "Số từ trung vị": int(d["n_words"].median()), "Số từ TB": round(d["n_words"].mean(), 1),
        })
    table = pd.DataFrame(rows)
    print(table.to_string(index=False))
    write_results_section("DATA", results_markdown(df, table))

    fig, axes = plt.subplots(2, 2, figsize=(12, 8.2), dpi=200,
                             gridspec_kw=dict(height_ratios=[1, 1.25], hspace=0.42, wspace=0.32))

    # (a) Ngành hàng
    cnt = df["category"].value_counts()
    n_prod = df.groupby("category")["product_name"].nunique()
    hbar(axes[0, 0], [f"{CATEGORY_VI[c]}\n({vn(n_prod[c])} sản phẩm)" for c in cnt.index], cnt.values,
         "(a) Số review theo ngành hàng")

    # (b) Điện thoại theo hãng
    ph = df[df["category"] == "dien_thoai"]["group"].value_counts()
    hbar(axes[0, 1], ph.index.tolist(), ph.values, f"(b) Điện thoại: số review theo hãng ({vn(ph.sum())} review)")
    axes[0, 1].tick_params(axis="y", labelsize=8.5)

    # (c) Số sao theo ngành hàng: thanh 100% xếp chồng, 1★ bên trái → 5★ bên phải
    ax = axes[1, 0]
    share = pd.crosstab(df["category"], df["stars"], normalize="index").reindex(order) * 100
    y = np.arange(len(order))[::-1]
    left = np.zeros(len(order))
    for s, color, tcolor in zip(range(1, 6), STAR_COLORS, STAR_TEXT):
        v = share[s].values
        ax.barh(y, v, left=left, color=color, height=0.55, edgecolor="white", linewidth=1.5, label=f"{s} ★")
        for yi, l, w in zip(y, left, v):
            ax.text(l + w / 2, yi, f"{w:.0f}%", ha="center", va="center", fontsize=8.5, color=tcolor)
        left += v
    ax.set_yticks(y, [f"{CATEGORY_VI[c]}\nTB {df[df.category == c].stars.mean():.2f} ★".replace(".", ",")
                      for c in order], fontsize=9, color=INK)
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_xlabel("Tỷ lệ review trong ngành hàng", fontsize=9, color=INK_2)
    ax.set_title("(c) Phân bố số sao theo ngành hàng", loc="left", fontsize=11, color=INK)
    ax.legend(ncols=5, frameon=False, fontsize=8.5, loc="lower left", bbox_to_anchor=(0, -0.26),
              labelcolor=INK_2, handlelength=1.2, columnspacing=1.2)
    style(ax, grid_axis=None)

    # (d) Độ dài review
    ax = axes[1, 1]
    words = df["n_words"].clip(upper=MAX_WORDS + 1)
    bins = list(range(0, MAX_WORDS + 1, 5)) + [MAX_WORDS + 5]
    ax.hist(words, bins=bins, color=BLUE, edgecolor="white", linewidth=1)
    n_long = int((df["n_words"] > MAX_WORDS).sum())
    med, p95 = df["n_words"].median(), df["n_words"].quantile(0.95)
    ax.axvline(med, color=INK, linewidth=1, linestyle=(0, (3, 2)))
    top = ax.get_ylim()[1]
    ax.text(med + 1.5, top * 0.95, f"trung vị {med:.0f} từ", fontsize=8.5, color=INK, va="top")
    ax.text(0.98, 0.95, f"95% review ≤ {p95:.0f} từ\ndài nhất {vn(df['n_words'].max())} từ\n"
                        f"cột cuối: > {MAX_WORDS} từ ({vn(n_long)} review)",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color=INK_2, linespacing=1.5)
    ticks = list(range(0, MAX_WORDS, 20))                  # 0, 20, …, 80 và cột cuối "> 100"
    ax.set_xticks(ticks + [MAX_WORDS + 2.5], [str(x) for x in ticks] + [f">{MAX_WORDS}"])
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: vn(v)))
    ax.set_xlabel("Số từ trong review (sau làm sạch, trước tách từ)", fontsize=9, color=INK_2)
    ax.set_ylabel("Số review", fontsize=9, color=INK_2)
    ax.set_title("(d) Độ dài review", loc="left", fontsize=11, color=INK)
    style(ax, grid_axis="y")

    fig.suptitle(f"Bộ dữ liệu đánh giá thu thập từ Thế Giới Di Động: {vn(len(df))} review sau làm sạch",
                 x=0.01, ha="left", fontsize=13, color=INK)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor="white", bbox_inches="tight")
    print(f"Đã lưu {OUT}")


if __name__ == "__main__":
    main()
