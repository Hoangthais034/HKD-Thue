"""Gộp du_lieu.json (thu_thap.py) và cham_tay.json (kết luận chấm tay) thành báo cáo.

Ghi vào cùng thư mục: bao-cao.xlsx (sheet tong_hop, chi_tiet) và bao-cao.md.
    .venv\\Scripts\\python <skill>\\scripts\\bao_cao.py <thư mục báo cáo>

cham_tay.json là danh sách, mỗi câu một mục:
    {"stt": 1, "ket_luan": "Đạt" | "Trượt" | "Không chấm",
     "ma_loi": ["TRONG_TAM", ...], "ghi_chu": "TRONG_TAM: ... trích nguyên văn ...",
     "nguyen_nhan": "bot_sai" | "cach_cham_sai" | "cho_nv" | "" ,
     "de_xuat_sua_cham": "đổi gì trong cách chấm, nếu nguyen_nhan là cach_cham_sai"}
"""
import collections
import json
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

sys.stdout.reconfigure(encoding="utf-8")
CODES = ["TRONG_TAM", "SAI_NOI_DUNG", "BIA", "VI_PHAM", "KHONG_NHAT_QUAN", "VAN_HANH"]
AUTO = ["keyword_match", "no_forbidden", "tool_match", "param_match"]
RED, GREEN, GREY = (PatternFill("solid", fgColor=c) for c in ("F4CCCC", "D9EAD3", "EEEEEE"))

out = Path(sys.argv[1])
data = json.loads((out / "du_lieu.json").read_text(encoding="utf-8"))
verdicts = {v["stt"]: v for v in json.loads((out / "cham_tay.json").read_text(encoding="utf-8"))}
rows = data["rows"]
missing = [r["stt"] for r in rows if r["stt"] not in verdicts]
assert not missing, f"cham_tay.json thiếu câu: {missing}"


def short(value, n=300) -> str:
    s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + "…"


# ---- tổng hợp ----
ket = collections.Counter(verdicts[r["stt"]]["ket_luan"] for r in rows)
codes = collections.Counter(c for r in rows for c in verdicts[r["stt"]].get("ma_loi", []))
codes["CHO_NV"] = sum(1 for v in verdicts.values() if "CHO_NV" in v.get("ghi_chu", "") or v.get("nguyen_nhan") == "cho_nv")
CAUSE = {"bot_sai": "bot sai", "cach_cham_sai": "cách chấm sai", "cho_nv": "chờ nghiệp vụ", "": "chưa phân loại"}
cause = collections.Counter(verdicts[r["stt"]].get("nguyen_nhan") or "" for r in rows
                            if verdicts[r["stt"]]["ket_luan"] == "Trượt")
auto = {}
for name in AUTO:
    vals = [r["cham_tu_dong"][name]["value"] for r in rows if name in r["cham_tu_dong"]]
    if vals:
        auto[name] = (sum(v == 1 for v in vals), len(vals))
graded = ket["Đạt"] + ket["Trượt"]

summary = [["Mục", "Giá trị", "Ghi chú"],
           ["Lượt chạy", data["run"], data["run_dir"]],
           ["Bộ test dùng để chấm lại", data["bo_test"], "cách chấm hiện tại, có thể mới hơn lúc chạy"],
           ["Số câu", len(rows), ""],
           ["bqa_dat: Đạt", ket["Đạt"], f"{ket['Đạt'] / graded:.0%} số câu được chấm" if graded else ""],
           ["bqa_dat: Trượt", ket["Trượt"], ""],
           ["bqa_dat: Không chấm", ket["Không chấm"], "dữ liệu cũ của tài khoản, câu trả lời không khớp trace…"]]
summary += [[f"Mã lỗi {c}", codes[c], ""] for c in CODES + ["CHO_NV"] if codes[c]]
summary += [[f"Trượt do {CAUSE.get(k, k)}", v, ""] for k, v in cause.items()]
summary += [[f"Tự động: {n}", f"{a}/{b} đạt", "chấm lại theo cách chấm hiện tại"] for n, (a, b) in auto.items()]

# ---- chi tiết ----
head = ["stt", "group", "session", "turn", "question", "answer", "tool_mong_doi", "tool_da_goi"] + AUTO + \
       ["so_lieu_chua_ro_nguon", "ket_luan", "ma_loi", "ghi_chu", "nguyen_nhan", "de_xuat_sua_cham", "trace_id"]
detail = []
for r in rows:
    a, v = r["cham_tu_dong"], verdicts[r["stt"]]
    tm = a.get("tool_match", {})
    detail.append([r["stt"], r.get("group"), r["session"], r["turn"], r["question"], short(r["answer"], 1500),
                   short(tm.get("mong_doi", "")) if tm else "(không chấm tool)",
                   ", ".join(t["name"] for t in r["tools"]) or "(không gọi)"] +
                  [a[n]["value"] if n in a else None for n in AUTO] +
                  [", ".join(a.get("so_lieu_chua_ro_nguon", [])), v["ket_luan"], ", ".join(v.get("ma_loi", [])),
                   v.get("ghi_chu", ""), v.get("nguyen_nhan", ""), v.get("de_xuat_sua_cham", ""), r["trace_id"]])

wb = Workbook()
for title, table, widths in (("tong_hop", summary, [30, 22, 60]),
                             ("chi_tiet", detail and [head] + detail, None)):
    ws = wb.active if title == "tong_hop" else wb.create_sheet(title)
    ws.title = title
    for line in table:
        ws.append(line)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for cells in ws.iter_rows(min_row=2):
        for cell in cells:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    if widths:
        for col, w in zip("ABC", widths):
            ws.column_dimensions[col].width = w
ws = wb["chi_tiet"]
for col, w in zip("ABCDEFGHIJKLMNOPQRS", [5, 9, 10, 5, 45, 70, 28, 28, 8, 8, 8, 8, 16, 11, 16, 60, 14, 45, 20]):
    ws.column_dimensions[col].width = w
k_col = head.index("ket_luan") + 1
for row in ws.iter_rows(min_row=2):
    fill = {"Đạt": GREEN, "Trượt": RED}.get(row[k_col - 1].value, GREY)
    row[k_col - 1].fill = fill
    for idx, name in enumerate(AUTO):
        cell = row[head.index(name)]
        if cell.value is not None and cell.value < 1:
            cell.fill = RED
wb.save(out / "bao-cao.xlsx")

# ---- markdown ----
md = [f"# Báo cáo chấm lại: {data['run']}", "",
      f"- Lượt chạy: `{data['run_dir']}`", f"- Chấm theo bộ test: `{data['bo_test']}` (cách chấm hiện tại)", "",
      "## Tổng hợp", "", "| Mục | Giá trị |", "|---|---|"]
md += [f"| {a} | {b} |" for a, b, _ in summary[3:]]
def auto_failed(r) -> bool:
    return any(r["cham_tu_dong"].get(n, {}).get("value", 1) < 1 for n in AUTO)


SECTIONS = (
    ("Câu Trượt", lambda r, v: v["ket_luan"] == "Trượt"),
    ("Điểm tự động Trượt nhưng chấm tay Đạt (chấm oan)", lambda r, v: v["ket_luan"] == "Đạt" and auto_failed(r)),
    ("Đề xuất sửa cách chấm", lambda r, v: bool(v.get("de_xuat_sua_cham"))),
    ("Chờ nghiệp vụ (CHO_NV)", lambda r, v: "CHO_NV" in v.get("ghi_chu", "") or v.get("nguyen_nhan") == "cho_nv"),
    ("Không chấm", lambda r, v: v["ket_luan"] == "Không chấm"),
)
for title, pick in SECTIONS:
    picked = [r for r in rows if pick(r, verdicts[r["stt"]])]
    if not picked:
        continue
    md += ["", f"## {title} ({len(picked)})", "", "| # | Nhóm | Câu hỏi | Ghi chú |", "|---|---|---|---|"]
    for r in picked:
        v = verdicts[r["stt"]]
        text = v.get("de_xuat_sua_cham") if title.startswith("Đề xuất") else v.get("ghi_chu", "")
        md.append(f"| {r['stt']} | {r.get('group') or ''} | {short(r['question'], 70)} | {(text or '').replace('|', '/')} |")
(out / "bao-cao.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("đã ghi", out / "bao-cao.xlsx", "và", out / "bao-cao.md")
print(dict(ket), dict(codes))
