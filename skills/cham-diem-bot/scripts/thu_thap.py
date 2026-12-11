"""Thu thập mọi thứ cần để chấm lại một lượt chạy bot-eval của bot thuế hộ kinh doanh.

CHỈ ĐỌC: đọc thư mục runs/ của bot-eval, file bộ test trong 03-langfuse-hkd, và trace bot trên Langfuse.
Không ghi gì lên Langfuse, không sửa bot-eval. Kết quả ghi vào thư mục báo cáo (mặc định
hkd2026-docs/03-langfuse-hkd/bao-cao-cham-diem/<tên thư mục lượt chạy>/du_lieu.json).

Chạy bằng Python của bot-eval (cần langfuse, openpyxl, python-dotenv và các hàm chấm của run_eval.py):
    cd <thư mục dự án>/bot-eval
    .venv\\Scripts\\python <skill>\\scripts\\thu_thap.py runs\\<thư mục lượt chạy>
"""
import argparse
import collections
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_CWD = Path.cwd()
ROOT = Path(os.environ.get("HKD_ROOT") or next((p for p in (_CWD, *_CWD.parents) if (p / "bot-eval").is_dir()), _CWD))
BOT_EVAL = ROOT / "bot-eval"
DOCS = ROOT / "hkd2026-docs" / "03-langfuse-hkd"
LOCAL_TZ = timezone(timedelta(hours=7))  # started_at trong config.json là giờ máy

sys.path.insert(0, str(BOT_EVAL))
from dotenv import load_dotenv  # noqa: E402
from run_eval import (comparable_text, facts_in, items_from_xlsx, keyword_found,  # noqa: E402
                      params_match)

sys.stdout.reconfigure(encoding="utf-8")


def dataset_file(dataset: str) -> Path | None:
    """File bộ test trong bot-eval-final ứng với tên dataset (tên dataset có thể thêm hậu tố như -v2)."""
    files = sorted((DOCS / "bot-eval-final").glob("*.xlsx"), key=lambda p: -len(p.stem))
    return next((p for p in files if dataset.startswith(p.stem)), None)


def key_of(question: str, session, turn) -> tuple:
    return comparable_text(question).strip(), session or None, int(turn) if turn not in (None, "") else None


def user_text(root) -> str:
    """Câu người dùng trong input của trace gốc "matrix" (phần sau khối hướng dẫn hệ thống)."""
    return comparable_text(str(root.input).split("```\n\n", 1)[-1]).strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--out", type=Path, help="thư mục ghi du_lieu.json")
    ap.add_argument("--no-trace", action="store_true", help="không đọc Langfuse")
    args = ap.parse_args()
    run_dir = args.run_dir if args.run_dir.is_absolute() else BOT_EVAL / args.run_dir
    config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    rows = json.loads((run_dir / "result.json").read_text(encoding="utf-8"))
    out = args.out or DOCS / "bao-cao-cham-diem" / run_dir.name
    out.mkdir(parents=True, exist_ok=True)

    # Cách chấm hiện tại trong bộ test (có thể mới hơn lúc chạy)
    # Dataset tách riêng vài câu (tên không khớp file nào) thì tìm câu trong mọi file final
    current = {}
    path = dataset_file(config["dataset"])
    for p in [path] if path else sorted((DOCS / "bot-eval-final").glob("*.xlsx")):
        for item in items_from_xlsx(p):
            current.setdefault(key_of(item["question"], item.get("session"), item.get("turn")), item)
    print("bộ test:", path.name if path else "tên dataset không khớp file nào, tìm câu trong mọi file final",
          f"({len(current)} câu)")

    # Trace bot trong khung giờ chạy (chỉ đọc)
    roots, steps_of, langfuse = [], {}, None
    if not args.no_trace:
        load_dotenv(BOT_EVAL / ".env")
        from langfuse import Langfuse
        api = Langfuse(additional_headers={"cf-access-token": os.environ["CF_ACCESS_TOKEN"]}).api
        # Chỉ ghi địa chỉ trang và mã project (để báo cáo dựng link mở trace), không ghi khoá
        projects = api.projects.get().data
        langfuse = {"host": os.environ.get("LANGFUSE_HOST", "").rstrip("/"),
                    "project": projects[0].id if projects else None}
        t0 = datetime.fromisoformat(config["started_at"]).replace(tzinfo=LOCAL_TZ) - timedelta(minutes=2)
        t1 = datetime.fromtimestamp((run_dir / "result.json").stat().st_mtime, LOCAL_TZ) + timedelta(minutes=5)
        cursor = None
        while True:
            page = api.observations.get_many(name="matrix", is_root_observation=True, fields="core,basic,io",
                                             limit=100, cursor=cursor, from_start_time=t0, to_start_time=t1)
            roots += page.data
            cursor = getattr(page.meta, "cursor", None)
            if not page.data or not cursor:
                break
        user = os.environ.get("BOT_TRACE_USER_ID")
        if not user:  # tài khoản test = user xuất hiện nhiều nhất trong các trace khớp câu hỏi
            asked = {comparable_text(r["input"]["question"]).strip()[:60] for r in rows}
            users = collections.Counter(o.user_id for o in roots if user_text(o)[:60] in asked)
            user = users.most_common(1)[0][0] if users else None
        roots = [o for o in roots if o.user_id == user]
        print("trace bot trong khung giờ:", len(roots), "| user:", "đã xác định" if user else "không rõ")

    used = set()
    out_rows = []
    for i, r in enumerate(rows, 1):
        q = r["input"]["question"]
        meta = r.get("metadata") or {}
        k = key_of(q, meta.get("session_id"), meta.get("turn_index"))
        item = current.get(k, {})
        exp_run = r.get("expected_output") or {}
        expected = exp_run.get("expected_answer") or item.get("expected_answer") or ""
        output = r.get("output") or ""
        text = comparable_text(output)

        # Trace: câu người dùng trùng nhất (bằng hẳn, rồi mới tới khớp đầu câu), chưa dùng cho câu khác
        qc = comparable_text(q).strip()
        cands = [o for o in roots if o.trace_id not in used and (user_text(o) == qc or user_text(o).startswith(qc[:60]))]
        cands.sort(key=lambda o: (user_text(o) != qc, o.start_time))
        tools, root, tool_text = [], cands[0] if cands else None, ""
        if root:
            used.add(root.trace_id)
            if root.trace_id not in steps_of:
                steps_of[root.trace_id] = api.observations.get_many(trace_id=root.trace_id, fields="core,basic,io",
                                                                   limit=100).data
            for o in sorted(steps_of[root.trace_id], key=lambda o: o.start_time):
                if "__" in (o.name or ""):
                    # Dò số liệu trên kết quả đầy đủ; chỉ lưu 4000 ký tự đầu để đọc
                    tool_text += "\n" + str(o.output)
                    tools.append({"name": o.name, "input": o.input, "output": str(o.output)[:4000]})

        # Chấm tự động theo cách chấm HIỆN TẠI của bộ test
        auto = {}
        kws, forb = item.get("keywords", []), item.get("forbidden", [])
        if kws:
            hit = [w for w in kws if keyword_found(w, text)]
            auto["keyword_match"] = {"value": round(len(hit) / len(kws), 2),
                                     "trung": hit, "truot": [w for w in kws if w not in hit]}
        if forb:
            bad = [w for w in forb if keyword_found(w, text)]
            auto["no_forbidden"] = {"value": float(not bad), "cum_cam_gap": bad}
        if root is not None:
            called = [t["name"] for t in tools]
            if "expected_tool" in item:
                et = item["expected_tool"]
                auto["tool_match"] = {"value": float(set(et) <= set(called) if et else not called),
                                      "mong_doi": et or "none (không gọi tool)", "da_goi": called}
            if item.get("expected_params"):
                auto["param_match"] = {"value": float(params_match(item["expected_params"], [t["input"] for t in tools])),
                                       "mong_doi": item["expected_params"]}
            known = facts_in(q) | facts_in(tool_text)
            auto["so_lieu_chua_ro_nguon"] = sorted(facts_in(output) - known)

        out_rows.append({
            "stt": i, "session": meta.get("session_id"), "turn": meta.get("turn_index"),
            "group": meta.get("group") or item.get("group"), "question": q, "answer": output,
            "expected_answer": expected,
            "cho_nv": "CẦN XÁC" in expected.upper(),
            "trace_id": root.trace_id if root else None, "trace_cham": r.get("trace_id"), "tools": tools,
            "diem_bot_eval": {n: s.get("value") for n, s in (r.get("scores") or {}).items()},
            "ghi_chu_bot_eval": {n: s.get("comment") for n, s in (r.get("scores") or {}).items() if s.get("comment")},
            "cham_tu_dong": auto,
        })

    data = {"run_dir": str(run_dir), "dataset": config["dataset"], "run": config["run"],
            "bo_test": path.name if path else None, "langfuse": langfuse, "rows": out_rows}
    (out / "du_lieu.json").write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str), encoding="utf-8")

    found = sum(1 for x in out_rows if x["trace_id"])
    print(f"đã ghi {out / 'du_lieu.json'}: {len(out_rows)} câu, {found} câu có trace")
    for name in ("keyword_match", "no_forbidden", "tool_match", "param_match"):
        vals = [x["cham_tu_dong"][name]["value"] for x in out_rows if name in x["cham_tu_dong"]]
        if vals:
            print(f"  {name:15} {sum(v == 1 for v in vals)}/{len(vals)} đạt")


main()
