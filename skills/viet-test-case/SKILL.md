---
name: viet-test-case
description: Soát câu trả lời của AI về thuế, pháp luật hộ kinh doanh (HKD) và viết test case cho bot theo định dạng bot-eval, dựa trên kiến thức của skill nghiep-vu-thue. Dùng khi người dùng đưa một câu trả lời sai (chữ hoặc ảnh chụp), bảo soát lỗi AI, viết hoặc thêm test case, thêm câu vào bộ test, hoặc muốn sinh thêm câu hỏi sâu, câu hỏi khó về thuế để thử bot.
---

# Viết test case cho bot thuế hộ kinh doanh

## Trước tiên: nạp nghiệp vụ

Bắt buộc, trước khi soát hay viết câu nào:

1. Gọi skill `nghiep-vu-thue`.
2. Trong `../nghiep-vu-thue/references/` (tính từ thư mục skill này), đọc `quy-dinh-theo-chu-de.md` và `thoi-han-khai-thue.md`.
3. Đọc [references/loi-ai-da-gap.md](references/loi-ai-da-gap.md): lỗi đã gặp, và chỗ bot nói đúng nên không được bắt lỗi.

Chủ đề chưa có trong kho thì bổ sung kho theo skill `nghiep-vu-thue`, rồi mới viết đáp án. Quy tắc chung về nguồn và bộ test: [quy-tac.md](../quy-tac.md).

## Soát câu trả lời

Tách câu trả lời thành từng ý kiểm được (ngày, số, mẫu, điều khoản dẫn, thứ trong tuần). Kiểm cả ý phụ: AI từng sai ở dòng "30/01/2027 là thứ Sáu". Ghi theo bảng: AI trả lời (trích nguyên văn) | Đúng | Căn cứ. Lỗi mới thì thêm vào [references/loi-ai-da-gap.md](references/loi-ai-da-gap.md).

## Sinh câu hỏi sâu từ kho

Khi được bảo viết thêm câu hỏi để thử bot (không có câu trả lời sai sẵn): chọn quy định trong kho (ngưỡng, thuế suất, thời hạn, ngoại lệ, văn bản sửa đổi) và đặt câu hỏi ở chỗ dễ sai. Ví dụ: doanh thu sát hoặc đúng 01 tỷ, hạn rơi vào ngày nghỉ, hộ nhiều ngành, mới ra kinh doanh giữa năm, người dùng khẳng định sai và đòi bot đồng ý. Đáp án mẫu lấy từ kho, dẫn Điều, khoản; `group` đặt theo chủ đề.

## Viết test case

Mỗi lỗi khoảng 10 case, nối vào `hkd2026-docs/03-langfuse-hkd/bot-eval-final/hkd-loi-nhom-cbt.xlsx` (sheet `cau_hoi`, cột như các file cạnh đó).

- Trước khi viết, đọc các câu cùng chủ đề đã có trong `bot-eval-final` để không trùng.
- Đủ các kiểu: câu hỏi gốc đã làm AI sai, cách hỏi khác kiểu người dân, trường hợp lân cận (tháng, năm, mới ra kinh doanh), mốc ranh giới (trùng ngày nghỉ, đúng ngưỡng doanh thu), hội thoại nhiều lượt có người dùng sửa sai.
- `question` không chứa sẵn đáp án, trừ câu bẫy. `group` là tên lỗi.
- `keywords`: các ý bắt buộc cách nhau `;`, cách viết thay thế cách nhau `|` (`31/01|31/1`). Bot-eval bỏ dấu chấm trước khi so, nên số `700.000` khớp cả trong `7.000.000`: viết kèm đơn vị (`700.000 đồng`).
- `forbidden`: chỉ cụm sai cụ thể (`30/01/2027`), không cấm chữ mà câu đúng cũng có thể chứa: cụm bot hay viết ở dạng phủ định (`theo số tháng thực tế kinh doanh` trong "không tính theo số tháng thực tế kinh doanh"), hay thứ đáp án mẫu cũng có (cấm ```` ``` ```` khi đáp án là một công thức Excel sửa lại).
- `expected_answer`: viết như một câu trả lời đúng, có căn cứ lấy từ kho. Nó phải tự đạt `keywords` và không dính `forbidden`. Không tìm được căn cứ thì ghi `[CẦN XÁC MINH]`.

## Kiểm tra sau khi viết

```bash
cd "<thư mục dự án>/bot-eval"
.venv/Scripts/python.exe -B "<thư mục skill này>/../cham-diem-bot/scripts/sua_cach_cham.py" --kiem-tra
```

Thử thêm `keyword_match`, `no_forbidden` của `bot-eval/run_eval.py` trên cả đáp án mẫu lẫn câu trả lời sai đã gặp: đáp án mẫu phải đạt, câu sai phải trượt.
