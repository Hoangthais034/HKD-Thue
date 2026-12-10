# Quy tắc chung khi làm việc về hộ kinh doanh

## Nguồn pháp luật

- Mọi kết luận về luật phải dẫn được Điều, khoản của văn bản chính thức trong `skills/nghiep-vu-thue-hkd/references/` của plugin. Không trả lời từ trí nhớ: luật HKD đổi nhiều lần trong năm 2026.
- Văn bản lấy từ congbao.chinhphu.vn hoặc vanban.chinhphu.vn. Blog, báo, thuvienphapluat chỉ dùng để biết có văn bản nào.
- Chủ đề chưa có trong kho thì bổ sung kho trước. Không tìm được căn cứ thì ghi `[CẦN XÁC MINH]`, không đoán.
- Không lấy đáp án từ câu trả lời của AI, từ `bot-eval/datasets/cau_hoi_mau.json` (còn ngưỡng 500 triệu đã cũ) hay từ blog.

## Trả lời câu hỏi của người dân

1. Nêu thẳng đáp án: ngày, số tiền, mẫu cụ thể. Rồi mới giải thích.
2. Dẫn văn bản trực tiếp điều chỉnh HKD (ví dụ NĐ 68), không chỉ dẫn luật chung.
3. Câu hỏi thiếu thông tin làm đáp án khác đi (doanh thu năm, khai tháng hay quý, mới ra kinh doanh) thì hỏi đúng thông tin đó, hoặc nêu từng trường hợp.
4. Người dân nói khác văn bản thì giữ đáp án đúng và giải thích, không đồng ý cho qua.
5. Xưng hô lịch sự, câu ngắn, không dùng viết tắt chưa giải thích.

## bot-eval và Langfuse

- `bot-eval` là repo của người khác: chỉ đọc, không sửa code, `.env`, runs. Không in khoá, token ra màn hình hay file.
- Langfuse chỉ đọc: không tạo, sửa, xoá dataset, item, score, annotation.

## Bộ test

- `hkd2026-docs/03-langfuse-hkd/bot-eval-final/` là nguồn duy nhất.
- Không sửa câu hỏi và câu trả lời mẫu đã có. Chỉ được đề xuất sửa cách chấm (keywords, forbidden, expected_tool, expected_params); người dùng đồng ý mới sửa. Câu mới thì nối vào cuối file.

## Dữ liệu riêng tư

- Báo cáo chấm điểm, ảnh chụp nhóm chat có thông tin của người khác: để trong máy, không gửi ra ngoài, không chép tên người vào test case.
