import io, sys
sys.path.insert(0, "D:/do-an/app")
import pandas as pd
from upload_utils import read_uploaded, guess_columns, parse_stars
csv_utf8 = "Mã đơn,Khách hàng,Nội dung đánh giá,Tên sản phẩm,Hãng,Số sao\n1,An,Pin trâu,iPhone 15,Apple,5\n2,Bình,\"Máy nóng, lag\",Galaxy A16,Samsung,2\n".encode("utf-8")
bx = io.BytesIO(); pd.DataFrame({"comment": ["tốt", "kém"], "rating": ["5 sao", "★★"]}).to_excel(bx, index=False)
cases = {
 "utf8.csv": csv_utf8,
 "excel_bom.csv": b"\xef\xbb\xbf" + csv_utf8,
 "cp1258;.csv": __import__("unicodedata").normalize("NFD", "noi_dung;san_pham;so_sao\nMàn hình đẹp;Máy A;4\n").encode("cp1258"),
 "utf16_tab.csv": "review\tsao\nGiao nhanh\t5\n".encode("utf-16"),
 "one_col.csv": "Pin tốt\nCamera đẹp\n".encode("utf-8"),
 "file.xlsx": bx.getvalue(),
 "empty.csv": b"",
 "spaces.csv": b"  \n \n",
 "header_only.csv": "noi_dung,so_sao\n".encode(),
 "blank_rows.csv": b"noi_dung,so_sao\n,\n,\n",
 "binary.csv": bytes(range(256)) * 4,
 "fake.xlsx": b"day khong phai excel",
 "report.pdf": b"%PDF-1.4",
}
for name, data in cases.items():
    try:
        df = read_uploaded(name, data)
        print(f"{name:16s} OK  {df.shape} cols={list(df.columns)} guess={guess_columns(df)}")
    except ValueError as e:
        print(f"{name:16s} LỖI {e}")
print(parse_stars(pd.Series(["5", "4.0", "3 sao", "★★★☆☆", "10", "abc", None, "0", "4,5"])).tolist())
