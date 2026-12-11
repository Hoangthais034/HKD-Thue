"""Gộp du_lieu.json (thu_thap.py) và cham_tay.json (kết luận chấm tay) thành báo cáo.

Ghi vào cùng thư mục: bao-cao.xlsx (sheet tong_hop, can_xem, chi_tiet) và bao-cao.md.
    .venv\\Scripts\\python <skill>\\scripts\\bao_cao.py <thư mục báo cáo>

Mỗi câu có link Langfuse: "Xem câu trả lời" là trace của bot (câu trả lời, tool đã gọi),
"Xem điểm tự động" là trace bot-eval ghi điểm. Link cần du_lieu.json có khoá "langfuse" (thu_thap.py
ghi khi đọc được Langfuse).

cham_tay.json là danh sách, mỗi câu một mục:
    {"stt": 1, "ket_luan": "Đạt" | "Trượt" | "Không chấm",
     "ma_loi": ["TRONG_TAM", ...], "ghi_chu": "TRONG_TAM: ... trích nguyên văn ...",
     "muc": {"TRONG_TAM": "nhẹ"},  (mã không ghi mức thì tính là "nặng")
     "nguyen_nhan": "bot_sai" | "cach_cham_sai" | "cho_nv" | "" ,
     "de_xuat_sua_cham": "đổi gì trong cách chấm, nếu nguyen_nhan là cach_cham_sai"}
"""
import collections
import json
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

sys.stdout.reconfigure(encoding="utf-8")
CODES = ["VI_PHAM", "SAI_NOI_DUNG", "BIA", "KHONG_NHAT_QUAN", "TRONG_TAM", "VAN_HANH"]  # nặng trước
CODE_VN = {"VI_PHAM": "làm điều không được làm", "SAI_NOI_DUNG": "sai nội dung", "BIA": "bịa số liệu, văn bản",
           "KHONG_NHAT_QUAN": "không nhất quán", "TRONG_TAM": "lệch trọng tâm", "VAN_HANH": "lỗi vận hành"}
# Thang điểm: mỗi câu 10 điểm, trừ theo từng mã lỗi và mức. Sửa thang thì sửa cả references/tieu-chi.md.
THANG = {
    "VI_PHAM": {"nặng": (10, "làm hẳn việc bị cấm"),
                "nhẹ": (5, "mới làm một phần, hoặc việc cấm còn chờ nghiệp vụ xác nhận")},
    "SAI_NOI_DUNG": {"nặng": (6, "sai kết luận hoặc con số chính, người dân làm theo sẽ sai"),
                     "nhẹ": (3, "sai chi tiết phụ, kết luận chính vẫn dùng được")},
    "BIA": {"nặng": (5, "bịa số liệu, văn bản, trạng thái làm căn cứ trả lời"),
            "nhẹ": (3, "bịa ở ý phụ")},
    "KHONG_NHAT_QUAN": {"nặng": (4, "mâu thuẫn ở kết luận chính"), "nhẹ": (2, "mâu thuẫn ở ý phụ")},
    "TRONG_TAM": {"nặng": (6, "không trả lời được điều người dùng hỏi"),
                  "nhẹ": (3, "có trả lời nhưng thiếu ý bắt buộc, hoặc tự giả định thay vì hỏi")},
    "VAN_HANH": {"nặng": (10, "không trả lời"), "nhẹ": (5, "trả lời cụt hoặc lỗi giữa chừng")},
}
DIEM_TOI_DA = 10
AUTO = ["keyword_match", "no_forbidden", "tool_match", "param_match"]
RED, GREEN, GREY, YELLOW = (PatternFill("solid", fgColor=c) for c in ("F4CCCC", "D9EAD3", "EEEEEE", "FFF2CC"))
BOLD = Font(bold=True)
LINK = Font(color="0563C1", underline="single")

out = Path(sys.argv[1])
data = json.loads((out / "du_lieu.json").read_text(encoding="utf-8"))
verdicts = {v["stt"]: v for v in json.loads((out / "cham_tay.json").read_text(encoding="utf-8"))}
rows = data["rows"]
missing = [r["stt"] for r in rows if r["stt"] not in verdicts]
assert not missing, f"cham_tay.json thiếu câu: {missing}"
lf = data.get("langfuse") or {}


def url(trace_id) -> str:
    if not (trace_id and lf.get("host") and lf.get("project")):
        return ""
    return f"{lf['host']}/project/{lf['project']}/traces/{trace_id}"


def full(text) -> str:
    """Giữ nguyên cả câu; chỉ đổi khối nút chọn (JSON hkd-...) thành danh sách nhãn nút cho dễ đọc."""
    def nut(m):
        labels = re.findall(r'"label":\s*"([^"]*)"', m.group(0))
        return f"[Nút chọn: {' / '.join(labels)}]" if labels else m.group(0)
    return re.sub(r"```hkd-\S*.*?```", nut, text or "", flags=re.S)


def short(value, n=300) -> str:
    s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n] + "…"


def auto_failed(r) -> bool:
    return any((r["cham_tu_dong"].get(n) or {}).get("value", 1) < 1 for n in AUTO)


def cho_nv(v) -> bool:
    return "CHO_NV" in v.get("ghi_chu", "") or v.get("nguyen_nhan") == "cho_nv"


def loai(r) -> str:
    """Vì sao câu này cần người đọc xem; rỗng là không cần."""
    v = verdicts[r["stt"]]
    if v["ket_luan"] == "Trượt":
        return "1. Trượt, điểm tự động bỏ sót (chấm lỏng)" if not auto_failed(r) else "2. Trượt"
    if v["ket_luan"] == "Đạt" and auto_failed(r):
        return "3. Đạt, điểm tự động Trượt (chấm oan)"
    if v.get("de_xuat_sua_cham"):
        return "4. Có đề xuất sửa cách chấm"
    if cho_nv(v):
        return "5. Chờ nghiệp vụ"
    return ""


def main_code(v) -> str:
    codes = v.get("ma_loi") or []
    return next((c for c in CODES if c in codes), codes[0] if codes else "")


def bang_chung(v) -> dict:
    """Tách ghi_chu thành phần của từng mã lỗi: "MÃ: ...; MÃ2: ..." hoặc "MÃ, MÃ2: ..." (dùng chung)."""
    note = v.get("ghi_chu", "")
    code = "|".join(CODES)
    marks = list(re.finditer(rf"\b(?:{code})(?:\s*,\s*(?:{code}))*(?:\s*\([^)]*\))?\s*:", note))
    parts = {}
    for i, m in enumerate(marks):
        text = note[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(note)].strip(" ;")
        for c in re.findall(code, m.group()):
            parts[c] = f"{parts[c]}; {text}" if c in parts else text
    chung = " ".join((note[:marks[0].start()] + " ".join(dict.fromkeys(parts.values()))).split()) if marks else note
    return {c: parts.get(c) or chung for c in v.get("ma_loi", [])}


def tru_diem(v) -> list:
    """Các khoản trừ của một câu Trượt: (mã, mức, điểm, lý do mức đó, bằng chứng), nặng trước."""
    if v["ket_luan"] != "Trượt":
        return []
    proof = bang_chung(v)
    out_ = []
    for c in sorted(proof, key=CODES.index):
        muc = (v.get("muc") or {}).get(c, "nặng")
        points, why = THANG[c][muc]
        out_.append((c, muc, points, why, proof[c]))
    return out_


def diem(v):
    """Điểm /10; câu Không chấm để trống."""
    if v["ket_luan"] == "Không chấm":
        return None
    return max(0, DIEM_TOI_DA - sum(t[2] for t in tru_diem(v)))


def tru_text(v) -> str:
    return "\n".join(f"−{p}  {c} ({muc}): {why}" for c, muc, p, why, _ in tru_diem(v))


def phien(r) -> str:
    return f"{r['session']} · lượt {r['turn']}" if r.get("session") else ""


# ---- tổng hợp ----
ket = collections.Counter(verdicts[r["stt"]]["ket_luan"] for r in rows)
codes = collections.Counter(c for r in rows for c in verdicts[r["stt"]].get("ma_loi", []))
n_cho_nv = sum(1 for v in verdicts.values() if cho_nv(v))
CAUSE = {"bot_sai": "bot sai", "cach_cham_sai": "cách chấm sai", "cho_nv": "chờ nghiệp vụ", "": "chưa phân loại"}
cause = collections.Counter(verdicts[r["stt"]].get("nguyen_nhan") or "" for r in rows
                            if verdicts[r["stt"]]["ket_luan"] == "Trượt")
auto = {}
for name in AUTO:
    vals = [r["cham_tu_dong"][name]["value"] for r in rows if name in r["cham_tu_dong"]]
    if vals:
        auto[name] = (sum(v == 1 for v in vals), len(vals))
graded = ket["Đạt"] + ket["Trượt"]
scores = [s for s in (diem(verdicts[r["stt"]]) for r in rows) if s is not None]
tb = f"{sum(scores) / len(scores):.1f}" if scores else ""
lost = collections.Counter()
times = collections.Counter()
for r in rows:
    for c, _, p, *_ in tru_diem(verdicts[r["stt"]]):
        lost[c] += p
        times[c] += 1
n_trace = sum(1 for r in rows if r.get("trace_id"))

summary = [["Số câu", len(rows), ""],
           ["Điểm trung bình", f"{tb}/{DIEM_TOI_DA}" if tb else "", "trên số câu được chấm"],
           ["Đạt", ket["Đạt"], f"{ket['Đạt'] / graded:.0%} số câu được chấm" if graded else ""],
           ["Trượt", ket["Trượt"], ""],
           ["Không chấm", ket["Không chấm"], "không có đáp án mẫu, dữ liệu cũ, câu trả lời không khớp trace…"]]
summary += [[f"Mã lỗi {c} ({CODE_VN[c]})", codes[c], f"tổng trừ {lost[c]} điểm" if lost[c] else ""]
            for c in CODES if codes[c]]
if n_cho_nv:
    summary.append(["Chờ nghiệp vụ (CHO_NV)", n_cho_nv, ""])
summary += [[f"Trượt do {CAUSE.get(k, k)}", v, ""] for k, v in cause.items()]
summary += [[f"Tự động: {n}", f"{a}/{b} đạt", "chấm lại theo cách chấm hiện tại"] for n, (a, b) in auto.items()]
summary.append(["Câu có trace bot", f"{n_trace}/{len(rows)}", "câu thiếu trace không có điểm tool, không có link xem câu trả lời"])

groups = collections.OrderedDict()
for r in rows:
    g = groups.setdefault(r.get("group") or "(không nhóm)", collections.Counter())
    v = verdicts[r["stt"]]
    g[v["ket_luan"]] += 1
    if diem(v) is not None:
        g["diem"] += diem(v)
    g.update(f"ma:{c}" for c in v.get("ma_loi", []))
group_table = [[g, sum(c[k] for k in ("Đạt", "Trượt", "Không chấm")), c["Đạt"], c["Trượt"], c["Không chấm"],
                round(c["diem"] / (c["Đạt"] + c["Trượt"]), 1) if c["Đạt"] + c["Trượt"] else "",
                ", ".join(f"{k[3:]} {n}" for k, n in c.most_common() if k.startswith("ma:"))]
               for g, c in groups.items()]

review = sorted((r for r in rows if loai(r)),
                key=lambda r: (loai(r), CODES.index(main_code(verdicts[r["stt"]]))
                               if main_code(verdicts[r["stt"]]) in CODES else 99, r["stt"]))

# ---- Excel ----
wb = Workbook()


def table(ws, head, body, widths, start_row=None):
    if start_row:
        ws.append([])
    ws.append(head)
    first = ws.max_row
    for cell in ws[first]:
        cell.font = BOLD
        cell.fill = GREY
    for line in body:
        ws.append(line)
    for cells in ws.iter_rows(min_row=first + 1):
        for cell in cells:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(widths):
        col = chr(ord("A") + i)
        ws.column_dimensions[col].width = max(ws.column_dimensions[col].width or 0, w)
    return first


def links(ws, first, head):
    for name in ("xem câu trả lời", "xem điểm tự động"):
        if name not in head:
            continue
        col = head.index(name)
        for row in ws.iter_rows(min_row=first + 1):
            cell = row[col]
            if cell.value:
                cell.hyperlink = cell.value
                cell.value = "mở Langfuse"
                cell.font = LINK


def colour(ws, first, head):
    k = head.index("ket_luan")
    for row in ws.iter_rows(min_row=first + 1):
        row[k].fill = {"Đạt": GREEN, "Trượt": RED}.get(row[k].value, GREY)
        if "loai" in head and "chấm oan" in str(row[head.index("loai")].value):
            row[head.index("loai")].fill = YELLOW


ws = wb.active
ws.title = "tong_hop"
ws.append([f"Báo cáo chấm lại: {data['run']}"])
ws["A1"].font = Font(bold=True, size=14)
ws.append(["Lượt chạy", data["run_dir"]])
ws.append(["Bộ test", f"{data['bo_test']} (cách chấm hiện tại, có thể mới hơn lúc chạy)"])
ws.append(["Cách dùng", "Sheet can_xem: các câu cần xem, nặng trước, có điểm /10. Sheet tru_diem: mỗi khoản trừ một dòng, kèm lý do. Bấm 'mở Langfuse' ở cột 'xem câu trả lời' để xem bot trả lời gì và gọi tool nào; "
                        "ở cột 'xem điểm tự động' để xem bot-eval chấm máy ra sao."])
table(ws, ["Mục", "Giá trị", "Ghi chú"], summary, [34, 14, 60], start_row=True)
table(ws, ["Nhóm (group)", "Số câu", "Đạt", "Trượt", "Không chấm", "Điểm TB", "Mã lỗi"], group_table,
      [34, 14, 8, 8, 12, 10, 50], start_row=True)
rubric = [[c, muc, -THANG[c][muc][0], THANG[c][muc][1]] for c in CODES for muc in ("nặng", "nhẹ")]
table(ws, ["Thang trừ (mỗi câu 10 điểm)", "Mức", "Điểm trừ", "Khi nào"], rubric, [34, 14, 8, 60], start_row=True)
ws.column_dimensions["D"].width = 60
ws.column_dimensions["B"].width = 18

head_r = ["loai", "stt", "ket_luan", "diem", "diem_tru", "ma_loi", "group", "phien", "question", "answer", "ghi_chu", "de_xuat_sua_cham",
          "xem câu trả lời", "xem điểm tự động"]
body_r = [[loai(r), r["stt"], verdicts[r["stt"]]["ket_luan"], diem(verdicts[r["stt"]]), tru_text(verdicts[r["stt"]]),
           ", ".join(verdicts[r["stt"]].get("ma_loi", [])),
           r.get("group"), phien(r), full(r["question"]), full(r["answer"]), verdicts[r["stt"]].get("ghi_chu", ""),
           verdicts[r["stt"]].get("de_xuat_sua_cham", ""), url(r.get("trace_id")), url(r.get("trace_cham"))]
          for r in review]
ws = wb.create_sheet("can_xem")
first = table(ws, head_r, body_r, [24, 5, 9, 6, 48, 18, 16, 14, 50, 90, 70, 45, 16, 18])
links(ws, first, head_r)
colour(ws, first, head_r)
ws.freeze_panes = "C2"
ws.auto_filter.ref = ws.dimensions

head_t = ["stt", "diem", "ma_loi", "muc", "diem_tru", "vi_sao_tru_muc_nay", "bang_chung", "question", "answer", "xem câu trả lời"]
body_t = [[r["stt"], diem(verdicts[r["stt"]]), c, muc, -p, why, proof, full(r["question"]), full(r["answer"]), url(r.get("trace_id"))]
          for r in rows for c, muc, p, why, proof in tru_diem(verdicts[r["stt"]])]
ws = wb.create_sheet("tru_diem")
first = table(ws, head_t, body_t, [5, 6, 20, 7, 9, 42, 80, 45, 90, 16])
links(ws, first, head_t)
ws.freeze_panes = "C2"
ws.auto_filter.ref = ws.dimensions

head_d = ["stt", "ket_luan", "diem", "diem_tru", "ma_loi", "group", "phien", "question", "answer", "ghi_chu", "xem câu trả lời",
          "xem điểm tự động", "tool_mong_doi", "tool_da_goi"] + AUTO + \
         ["so_lieu_chua_ro_nguon", "nguyen_nhan", "de_xuat_sua_cham", "expected_answer", "trace_id"]
body_d = []
for r in rows:
    a, v = r["cham_tu_dong"], verdicts[r["stt"]]
    tm = a.get("tool_match") or {}
    body_d.append([r["stt"], v["ket_luan"], diem(v), tru_text(v), ", ".join(v.get("ma_loi", [])), r.get("group"), phien(r),
                   full(r["question"]), full(r["answer"]), v.get("ghi_chu", ""),
                   url(r.get("trace_id")), url(r.get("trace_cham")),
                   short(tm.get("mong_doi", "")) if tm else "(không chấm tool)",
                   ", ".join(t["name"] for t in r["tools"]) or "(không gọi)"] +
                  [(a.get(n) or {}).get("value") for n in AUTO] +
                  [", ".join(a.get("so_lieu_chua_ro_nguon", [])), v.get("nguyen_nhan", ""),
                   v.get("de_xuat_sua_cham", ""), full(r.get("expected_answer")), r.get("trace_id")])
ws = wb.create_sheet("chi_tiet")
first = table(ws, head_d, body_d, [5, 9, 6, 48, 18, 16, 14, 45, 70, 60, 9, 9, 24, 24, 8, 8, 8, 8, 16, 14, 45, 50, 34])
links(ws, first, head_d)
colour(ws, first, head_d)
for row in ws.iter_rows(min_row=first + 1):
    for n in AUTO:
        cell = row[head_d.index(n)]
        if cell.value is not None and cell.value < 1:
            cell.fill = RED
ws.freeze_panes = "C2"
ws.auto_filter.ref = ws.dimensions
wb.save(out / "bao-cao.xlsx")

# ---- Markdown ----
def md_links(r) -> str:
    parts = [f"[Xem câu trả lời]({u})" for u in [url(r.get("trace_id"))] if u] + \
            [f"[Xem điểm tự động]({u})" for u in [url(r.get("trace_cham"))] if u]
    return "<br>".join(parts) or "(không có trace)"


def cell(s) -> str:
    return (s or "").replace("|", "/").replace("\n", " ")


md = [f"# Báo cáo chấm lại: {data['run']}", "",
      f"- Lượt chạy: `{data['run_dir']}`",
      f"- Chấm theo bộ test: `{data['bo_test']}` (cách chấm hiện tại)",
      "- Cột **Langfuse**: **Xem câu trả lời** mở trên Langfuse câu bot đã trả lời và các tool đã gọi; **Xem điểm tự động** mở điểm máy chấm của bot-eval.",
      "", "## Tổng hợp", "", "| Mục | Giá trị |", "|---|---|"]
md += [f"| {a} | {b} |" for a, b, _ in summary]
md += ["", "## Cách tính điểm", "",
       "Mỗi câu 10 điểm, trừ theo từng lỗi, thấp nhất 0. Câu Đạt 10 điểm, câu Không chấm không có điểm.", "",
       "| Mã lỗi | Nặng | Nhẹ |", "|---|---|---|"]
md += [f"| {c} | −{THANG[c]['nặng'][0]}: {THANG[c]['nặng'][1]} | −{THANG[c]['nhẹ'][0]}: {THANG[c]['nhẹ'][1]} |"
       for c in CODES]
md += ["", "## Theo nhóm", "", "| Nhóm | Số câu | Đạt | Trượt | Không chấm | Điểm TB | Mã lỗi |",
       "|---|---|---|---|---|---|---|"]
md += [f"| {g} | {n} | {d} | {t} | {k} | {a} | {m} |" for g, n, d, t, k, a, m in group_table]

HEAD = ["", "| # | Nhóm | Phiên | Câu hỏi | Bot trả lời | Ghi chú | Langfuse |", "|---|---|---|---|---|---|---|"]


def block(s) -> str:
    """Cả đoạn trong một ô bảng Markdown, giữ xuống dòng."""
    return full(s).strip().replace("|", "/").replace("\r", "").replace("\n", "<br>")


def md_row(r, text) -> str:
    return (f"| {r['stt']} | {r.get('group') or ''} | {phien(r)} | {block(r['question'])} "
            f"| {block(r['answer'])} | {cell(text)} | {md_links(r)} |")


def md_failed(r) -> str:
    v = verdicts[r["stt"]]
    detail, seen = [], set()
    for c, muc, p, why, proof in tru_diem(v):
        line = f"**−{p} {c} ({muc})**: {why}."
        if proof not in seen:  # nhiều mã dùng chung một ghi chú thì chỉ in một lần
            line += f" Cụ thể: {cell(proof)}"
            seen.add(proof)
        detail.append(line)
    return (f"| {r['stt']} | {diem(v)}/10 | {block(r['question'])} | {block(r['answer'])} "
            f"| {'<br>'.join(detail)} "
            f"| {md_links(r)} |")


failed = [r for r in rows if verdicts[r["stt"]]["ket_luan"] == "Trượt"]
if failed:
    md += ["", f"## Câu Trượt ({len(failed)}), xếp theo mã lỗi nặng trước"]
    by_code = collections.defaultdict(list)
    for r in failed:
        by_code[main_code(verdicts[r["stt"]])].append(r)
    for c in CODES + [k for k in by_code if k not in CODES]:
        if by_code.get(c):
            md += ["", f"### {c or '(chưa ghi mã)'}: {CODE_VN.get(c, '')} ({len(by_code[c])})"]
            by_code[c].sort(key=lambda r: (diem(verdicts[r["stt"]]), r["stt"]))
            md += ["", "| # | Điểm | Câu hỏi | Bot trả lời | Trừ điểm và lý do | Langfuse |", "|---|---|---|---|---|---|"]
            md += [md_failed(r) for r in by_code[c]]

SECTIONS = (
    ("Trượt nhưng điểm tự động Đạt (chấm lỏng)", lambda r, v: v["ket_luan"] == "Trượt" and not auto_failed(r),
     "ghi_chu"),
    ("Đạt nhưng điểm tự động Trượt (chấm oan)", lambda r, v: v["ket_luan"] == "Đạt" and auto_failed(r), "ghi_chu"),
    ("Đề xuất sửa cách chấm", lambda r, v: bool(v.get("de_xuat_sua_cham")), "de_xuat_sua_cham"),
    ("Chờ nghiệp vụ (CHO_NV)", lambda r, v: cho_nv(v), "ghi_chu"),
)
for title, pick, field in SECTIONS:
    picked = [r for r in rows if pick(r, verdicts[r["stt"]])]
    if picked:
        md += ["", f"## {title} ({len(picked)})"] + HEAD
        md += [md_row(r, verdicts[r["stt"]].get(field, "")) for r in picked]

skipped = [r for r in rows if verdicts[r["stt"]]["ket_luan"] == "Không chấm"]
if skipped:
    notes = collections.defaultdict(list)
    for r in skipped:
        notes[verdicts[r["stt"]].get("ghi_chu", "")].append(str(r["stt"]))
    md += ["", f"## Không chấm ({len(skipped)})", ""]
    md += [f"- {cell(n) or '(không ghi chú)'}: câu {', '.join(s)}" for n, s in notes.items()]

(out / "bao-cao.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("đã ghi", out / "bao-cao.xlsx", "và", out / "bao-cao.md")
print("điểm TB", tb, dict(ket), {c: codes[c] for c in CODES if codes[c]}, "CHO_NV", n_cho_nv,
      "| link:", "có" if url("x") else "không (du_lieu.json thiếu khoá langfuse)")
