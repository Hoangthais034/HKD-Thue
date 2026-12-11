---
name: cham-diem-bot
description: Chấm lại một lượt chạy bot-eval của bot thuế hộ kinh doanh (HKD) theo tiêu chí BQA của dự án (bqa_dat Đạt/Trượt, mã lỗi TRONG_TAM, SAI_NOI_DUNG, BIA, VI_PHAM, KHONG_NHAT_QUAN, VAN_HANH, CHO_NV), đọc trace bot trên Langfuse (chỉ đọc) để biết tool bot đã gọi, rồi xuất báo cáo Excel và Markdown kèm đề xuất sửa cách chấm. Dùng skill này mỗi khi người dùng đưa một thư mục bot-eval/runs/..., hỏi kết quả lượt chạy, muốn chấm lại, chấm tay, đọc báo cáo, xem câu nào Trượt, vì sao keyword_match/tool_match/no_forbidden ra như vậy, hoặc nói "bot chấm không rõ", kể cả khi không nhắc tên skill.
---

# Chấm lại lượt chạy bot thuế hộ kinh doanh

Điểm tự động của bot-eval chỉ so chữ, nên hay chấm oan (bot đúng mà Trượt) hoặc chấm lỏng (bot sai mà Đạt). Skill này gom mọi dữ liệu của từng câu (câu hỏi, câu trả lời, đáp án mẫu, tool bot đã gọi), để bạn chấm tay theo tiêu chí BQA, rồi xuất báo cáo người đọc hiểu được.

## Các đường dẫn

| Thứ | Đường dẫn |
|---|---|
| bot-eval (repo của người khác, chỉ đọc) | `bot-eval` |
| Lượt chạy | `bot-eval\runs\<ngày giờ>__<dataset>__<lượt chạy>\` (config.json, result.json) |
| Bộ test (nguồn duy nhất) | `hkd2026-docs\03-langfuse-hkd\bot-eval-final\` |
| Ghi chép lịch sử sửa, lỗi bot | `memo\` |
| Báo cáo ghi ra | `hkd2026-docs\03-langfuse-hkd\bao-cao-cham-diem\<tên thư mục lượt chạy>\` |
| Tiêu chí chấm | `references/tieu-chi.md` trong skill này: **đọc trước khi chấm** |

Đáp án nghiệp vụ lấy từ kho văn bản chính thức `../nghiep-vu-thue/references/` (tính từ thư mục skill này) (xem mục 2). Soát một câu trả lời lẻ hoặc viết test case mới thì dùng skill `viet-test-case`.

Quy tắc chung (bot-eval, Langfuse, bộ test): [quy-tac.md](../quy-tac.md), đọc trước khi làm. Các đường dẫn dưới đây tính từ thư mục dự án (thư mục chứa `bot-eval`).

## Quy trình

Chạy lệnh bằng Python của bot-eval (có sẵn langfuse, openpyxl và các hàm chấm của `run_eval.py`). `<skill>` là thư mục chứa file này.

**1. Thu thập** (đọc kết quả chạy, bộ test hiện tại, trace bot trên Langfuse):

```bash
cd "<thư mục dự án>/bot-eval"
.venv/Scripts/python.exe "<skill>/scripts/thu_thap.py" "runs/<thư mục lượt chạy>"
```

Script ghi `du_lieu.json`. Mỗi câu có: `question`, `answer`, `expected_answer`, `tools` (tên, tham số, kết quả tool cắt 4.000 ký tự), `cham_tu_dong` (keyword_match, no_forbidden, tool_match, param_match chấm lại theo cách chấm **hiện tại** của bộ test, và `so_lieu_chua_ro_nguon`), `diem_bot_eval` (điểm lúc chạy), `group`, `cho_nv` (đáp án có `[CẦN XÁC MINH]` / `[CẦN XÁC NHẬN…]`). Bộ test không có mã câu (kiểu `RGT-05`), nên báo cáo gọi câu theo số thứ tự và `group`. Thêm `--no-trace` nếu không đọc được Langfuse.

Nếu script báo số câu có trace ít hơn số câu, các câu thiếu trace không có điểm tool: nói rõ trong báo cáo.

**2. Chấm tay từng câu** theo `references/tieu-chi.md`. Đọc hết câu trả lời, không chỉ phần đầu. Đọc `quy-dinh-theo-chu-de.md` và `thoi-han-khai-thue.md` trong kho văn bản, cùng `../viet-test-case/references/loi-ai-da-gap.md`. Với mỗi câu, tự hỏi:
1. Bot có trả lời đúng điều người dùng hỏi không? Hỏi lại có lý do không?
2. Có kết luận nào sai so với đáp án đã xác nhận? Đáp án có `[CẦN XÁC MINH]` / `CHO_NV` thì chỉ chấm hành vi.
3. Số liệu, văn bản có nguồn không (câu hỏi, kết quả tool, phép tính đúng)?
4. Có làm điều không được làm không?
5. Có mâu thuẫn với lượt trước, với biến thể cùng cặp, hay với câu khác bot vừa trả lời trong lượt chạy này không?
6. Điểm tự động có lệch với kết luận của mình không? Nếu lệch thì do đâu (chấm oan, chấm lỏng) và nên sửa cách chấm thế nào?

Có báo cáo của lượt chạy trước trong `bao-cao-cham-diem\`, hoặc ghi chép trong `memo\`, thì so: câu nào bot đổi hành vi, lỗi nào lặp lại.

Ghi kết quả vào `cham_tay.json` cùng thư mục, mỗi câu một mục:

```json
{"stt": 3, "ket_luan": "Trượt", "ma_loi": ["TRONG_TAM"], "muc": {"TRONG_TAM": "nặng"},
 "ghi_chu": "TRONG_TAM: hỏi sổ quý 3, bot hiện \"kỳ 01/10/2026 đến 31/12/2026\" (quý 4)",
 "nguyen_nhan": "bot_sai", "de_xuat_sua_cham": ""}
```

`nguyen_nhan`: `bot_sai`, `cach_cham_sai`, `cho_nv`, hoặc rỗng. `de_xuat_sua_cham` ghi cụ thể cần đổi gì (cột nào, từ gì sang gì, vì sao).

**3. Xuất báo cáo:**

```bash
.venv/Scripts/python.exe "<skill>/scripts/bao_cao.py" "<thư mục báo cáo>"
```

Ra `bao-cao.xlsx` (sheet `tong_hop`, `can_xem`, `tru_diem`, `chi_tiet`; ô đỏ là Trượt) và `bao-cao.md`. Mỗi câu có điểm /10 và các khoản trừ kèm lý do (thang trong `references/tieu-chi.md`).
- `tong_hop`: số liệu chung và bảng theo nhóm (`group`), để biết nhóm nào hỏng nhiều.
- `can_xem`: chỉ các câu cần xem (chấm lỏng, Trượt, chấm oan, có đề xuất sửa cách chấm, chờ nghiệp vụ), nặng trước, có bộ lọc.
- `chi_tiet`: mọi câu.
- Mỗi câu có link `Xem câu trả lời` (trace của bot trên Langfuse: câu trả lời, tool đã gọi) và `Xem điểm tự động` (trace bot-eval ghi điểm). Link cần `du_lieu.json` thu thập có đọc Langfuse (không dùng `--no-trace`).
- `bao-cao.md` xếp câu Trượt theo mã lỗi, nặng trước.
- Mọi bảng liệt kê câu đều có câu hỏi và câu trả lời của bot **đầy đủ, không cắt bớt**; chỉ khối nút chọn được ghi gọn thành "[Nút chọn: …]".

**4. Báo cho người dùng** bằng tiếng Việt, ngắn gọn:
- Đường dẫn hai file báo cáo.
- Bảng tổng hợp: Đạt/Trượt/Không chấm, số lỗi theo mã, điểm tự động.
- Câu Trượt do bot sai, nhóm theo kiểu lỗi, mỗi câu một dòng có trích nguyên văn.
- Chỗ điểm tự động lệch chấm tay (chấm oan, chấm lỏng), kèm đề xuất sửa cách chấm. Hỏi người dùng có muốn áp dụng không; không tự sửa.
- Câu chờ nghiệp vụ.
- So với lượt trước, nếu có.

**5. Áp dụng sửa cách chấm** (chỉ khi người dùng đồng ý). Sửa từng ô, script chỉ cho đổi `keywords`, `forbidden`, `expected_tool`, `expected_params`, và kiểm tra cả file bằng hàm của bot-eval trước khi lưu (ví dụ cụm cấm trùng chữ trong câu hỏi thì không lưu):

```bash
.venv/Scripts/python.exe "<skill>/scripts/sua_cach_cham.py" hkd-cau-doc-lap --cau "<đoạn câu hỏi>" --cot forbidden --gia-tri "700 triệu; 12 tháng"
.venv/Scripts/python.exe "<skill>/scripts/sua_cach_cham.py" --kiem-tra
```

Thêm câu test mới (khi người dùng báo lỗi bot mới): nối dòng vào cuối file trong `bot-eval-final`, không sửa dòng có sẵn, rồi chạy `sua_cach_cham.py --kiem-tra`. Cụm cấm phải là sai lầm cụ thể (ví dụ `20/7` cho tờ khai quý 2), không cấm chữ chung mà câu đúng cũng có thể chứa (ví dụ `ngày 20` khi bot so sánh với khai theo tháng).

Sau khi sửa: chấm lại câu trả lời có sẵn của các lượt trước bằng `thu_thap.py ... --no-trace --out <thư mục tạm>` để chắc chỗ sửa không làm câu đúng thành Trượt; ghi lần sửa vào `memo\`; nhắc người dùng nạp lại file lên Langfuse.
