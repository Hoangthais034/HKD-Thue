"""Sửa cách chấm của một câu trong bộ test bot-eval-final, hoặc kiểm tra cả bộ test.

Chỉ cho sửa 4 cột chấm: keywords, forbidden, expected_tool, expected_params. Không đụng câu hỏi,
câu trả lời mẫu, session, turn, group. Trước khi lưu, kiểm tra cả file bằng chính hàm của bot-eval;
có lỗi thì không lưu.

Chạy bằng Python của bot-eval:
    cd <thư mục dự án>/bot-eval
    .venv/Scripts/python.exe <skill>/scripts/sua_cach_cham.py --kiem-tra
    .venv/Scripts/python.exe <skill>/scripts/sua_cach_cham.py hkd-cau-doc-lap --cau "Tập đoàn chúng tôi" \
        --cot forbidden --gia-tri "700 triệu; 12 tháng"

--cau là một đoạn của câu hỏi, phải khớp đúng một dòng (thêm --session, --turn nếu trùng).
--gia-tri rỗng ("") là xoá ô.
"""
import argparse
import json
import os
import sys
from pathlib import Path

_CWD = Path.cwd()
ROOT = Path(os.environ.get("HKD_ROOT") or next((p for p in (_CWD, *_CWD.parents) if (p / "bot-eval").is_dir()), _CWD))
BOT_EVAL = ROOT / "bot-eval"
FINAL = ROOT / "hkd2026-docs" / "03-langfuse-hkd" / "bot-eval-final"
ALLOWED = ("keywords", "forbidden", "expected_tool", "expected_params")

sys.path.insert(0, str(BOT_EVAL))
from eval_ui.questions import header_errors, read_questions, row_errors  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


def problems(source) -> list[str]:
    errs = list(header_errors(source))
    errs += [f"dòng {i + 2}: {e}" for i, e in enumerate(row_errors(read_questions(source))) if e]
    return errs


def check_all() -> int:
    bad = 0
    for path in sorted(FINAL.glob("*.xlsx")):
        errs = problems(path)
        bad += bool(errs)
        print(f"{path.name}: {'không lỗi' if not errs else errs}")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("bo_test", nargs="?", help="tên file trong bot-eval-final, không cần .xlsx")
    ap.add_argument("--cau", help="đoạn câu hỏi để tìm dòng")
    ap.add_argument("--session")
    ap.add_argument("--turn")
    ap.add_argument("--cot", choices=ALLOWED)
    ap.add_argument("--gia-tri")
    ap.add_argument("--kiem-tra", action="store_true", help="chỉ kiểm tra mọi file, không sửa")
    args = ap.parse_args()

    if args.kiem_tra:
        sys.exit(check_all())
    if not (args.bo_test and args.cau and args.cot and args.gia_tri is not None):
        ap.error("cần bo_test, --cau, --cot, --gia-tri (hoặc --kiem-tra)")

    path = FINAL / f"{args.bo_test.removesuffix('.xlsx')}.xlsx"
    if args.cot == "expected_params" and args.gia_tri:
        json.loads(args.gia_tri)  # báo lỗi ngay nếu không phải JSON
    wb = load_workbook(path)
    ws = wb.worksheets[0]
    header = [c.value for c in ws[1]]
    col = {name: i for i, name in enumerate(header)}
    hits = []
    for row in ws.iter_rows(min_row=2):
        q = str(row[col["question"]].value or "")
        if args.cau not in q:
            continue
        if args.session and str(row[col["session"]].value or "") != args.session:
            continue
        if args.turn and str(row[col["turn"]].value or "") != str(args.turn):
            continue
        hits.append(row)
    if len(hits) != 1:
        sys.exit(f"--cau khớp {len(hits)} dòng, cần đúng 1: "
                 + "; ".join(str(r[col['question']].value)[:60] for r in hits[:5]))

    cell = hits[0][col[args.cot]]
    before = cell.value
    cell.value = args.gia_tri or None
    tmp = path.with_name(f"~tmp-{path.name}")
    wb.save(tmp)
    errs = problems(tmp)
    if errs:
        tmp.unlink()
        sys.exit(f"KHÔNG LƯU, file sẽ lỗi: {errs}")
    tmp.replace(path)
    print(f"{path.name} dòng {cell.row}, cột {args.cot}:\n  trước: {before}\n  sau:   {cell.value}")


main()
