"""Tìm văn bản mới trên Công báo và tải bản đã ký để bổ sung kho. Chỉ dùng thư viện chuẩn.

    python van_ban.py moi [--trang 20] [--tu-khoa "tiêu thụ đặc biệt"]
        Quét các trang "văn bản đăng Công báo", in văn bản liên quan hộ kinh doanh,
        đánh dấu số hiệu nào chưa có trong references/index.md. Không tải gì.

    python van_ban.py tai <link trang văn bản hoặc link PDF>... [--ra <thư mục>]
        Tải bản PDF đã ký (chỉ từ chinhphu.vn) rồi đọc ra file .txt bằng pdftotext.
        Hỏi người dùng trước khi chạy lệnh này.
"""
import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
INDEX = Path(__file__).resolve().parents[1] / "references" / "index.md"
LIST = "https://congbao.chinhphu.vn/van-ban-dang-cong-bao"
KEYWORDS = ["hộ kinh doanh", "cá nhân kinh doanh", "thuế thu nhập cá nhân", "thuế giá trị gia tăng",
            "quản lý thuế", "hóa đơn", "đăng ký thuế", "tiêu thụ đặc biệt", "xử phạt vi phạm hành chính về thuế",
            "gia hạn thời hạn nộp thuế", "giảm thuế"]
ITEM = re.compile(r'<a href="(/van-ban/[^"#]+\.htm)" title="([^"]*)" class="sapo"')
NUMBER = re.compile(r"\d+/(?:\d{4}/)?[A-ZĐ][A-ZĐ0-9\-]*")
PDF = re.compile(r'https://(?:congbaocdn|datafiles)\.chinhphu\.vn/[^"\'<> ]+\.pdf')


def get(url: str) -> bytes:
    host = urllib.parse.urlsplit(url).hostname or ""
    if not (host == "chinhphu.vn" or host.endswith(".chinhphu.vn")):
        sys.exit(f"Chỉ lấy văn bản từ chinhphu.vn: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as res:
        return res.read()


def moi(pages: int, keywords: list[str]) -> None:
    known = INDEX.read_text(encoding="utf-8")
    seen, found = set(), []
    for n in range(1, pages + 1):
        url = f"{LIST}.htm" if n == 1 else f"{LIST}/trang-{n}.htm"
        for path, title in ITEM.findall(get(url).decode("utf-8", "replace")):
            title = html.unescape(title)
            if path in seen:
                continue
            seen.add(path)
            if any(k.lower() in title.lower() for k in keywords):
                m = NUMBER.search(title)
                number = m.group(0) if m else "?"
                found.append((number in known, number, title, "https://congbao.chinhphu.vn" + path))
    print(f"Đã quét {len(seen)} văn bản trên {pages} trang, liên quan {len(found)}.")
    for have, number, title, link in sorted(found):
        print(f"\n[{'đã có' if have else 'CHƯA CÓ'}] {title[:200]}\n    {link}")


def tai(links: list[str], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for link in links:
        url = link
        if not urllib.parse.urlsplit(link).path.lower().endswith(".pdf"):
            pdfs = PDF.findall(get(link).decode("utf-8", "replace"))
            if not pdfs:
                print(f"Không thấy PDF đã ký trên trang: {link}")
                continue
            url = pdfs[0]
        data = get(url)
        if not data.startswith(b"%PDF"):
            print(f"File tải về không phải PDF: {url}")
            continue
        pdf = out / Path(urllib.parse.urlsplit(url).path).name
        pdf.write_bytes(data)
        print(f"Đã tải {pdf} ({len(data) // 1024} KB) từ {url}")
        if not shutil.which("pdftotext"):
            print("  Không có pdftotext: đọc PDF bằng công cụ khác.")
            continue
        txt = pdf.with_suffix(".txt")
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(txt)], check=True)
        chars = len(txt.read_text(encoding="utf-8", errors="replace").strip())
        print(f"  Chữ: {txt} ({chars} ký tự)" + ("; bản scan, cần OCR" if chars < 2000 else ""))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("moi")
    p.add_argument("--trang", type=int, default=20)
    p.add_argument("--tu-khoa", action="append", help="thêm từ khóa tên văn bản (lặp lại được)")
    p = sub.add_parser("tai")
    p.add_argument("links", nargs="+")
    p.add_argument("--ra", type=Path, default=Path(tempfile.gettempdir()) / "hkd-van-ban")
    args = ap.parse_args()
    if args.cmd == "moi":
        moi(args.trang, KEYWORDS + (args.tu_khoa or []))
    else:
        tai(args.links, args.ra)


main()
