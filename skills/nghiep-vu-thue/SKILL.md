---
name: nghiep-vu-thue
description: Kho kiến thức quy định thuế và pháp luật về hộ kinh doanh (HKD) lấy từ văn bản chính thức, kèm cách trả lời người dân. Dùng khi cần biết quy định đúng về thuế, kê khai, thời hạn, đăng ký, hóa đơn, xử phạt của hộ kinh doanh, khi trả lời câu hỏi của người dân, khi skill khác cần đáp án có căn cứ, hoặc khi cần cập nhật văn bản mới.
---

# Nghiệp vụ thuế hộ kinh doanh

Kho căn cứ nằm trong skill này, bắt đầu từ [references/index.md](references/index.md).

Đọc [quy tắc chung](../quy-tac.md) (nguồn, cách trả lời người dân) trước khi dùng.

## Tìm văn bản mới

Chạy khi người dùng bảo cập nhật kho, kiểm tra kho còn thiếu gì, hoặc gặp câu hỏi, câu trả lời dẫn văn bản chưa có trong `references/index.md`. `<skill>` là thư mục chứa file này.

```bash
python "<skill>/scripts/van_ban.py" moi --trang 60
```

Lệnh chỉ đọc danh sách trên Công báo, không tải gì. Nó in văn bản liên quan hộ kinh doanh và đánh dấu cái nào chưa có trong kho. Công báo đăng chậm vài tuần và danh sách chỉ lùi được theo số trang: văn bản đã biết số hiệu mà không thấy thì web search rồi lấy link trên chinhphu.vn.

Cũng soát văn bản bot dẫn trong các lượt chạy (cột `answer` của `du_lieu.json`): số hiệu không tìm thấy ở nguồn chính thức có thể là bot bịa.

Đưa người dùng danh sách văn bản định tải (số hiệu, nguồn, dung lượng), được đồng ý mới chạy:

```bash
python "<skill>/scripts/van_ban.py" tai <link trang văn bản hoặc PDF>... --ra <thư mục tạm>
```

Lệnh tải bản đã ký từ chinhphu.vn và đọc ra `.txt`. Bản scan thì OCR theo bước 1 dưới đây.

## Bổ sung kho

Chỉ sửa kho ở bản gốc của plugin. Đang dùng bản đã cài (nằm trong `.claude/plugins/cache/`) thì sửa sẽ mất khi cập nhật: báo người quản lý plugin.


1. Tìm văn bản (lệnh `moi` ở trên, hoặc web search) rồi tải bản PDF đã ký từ congbao.chinhphu.vn hoặc vanban.chinhphu.vn. Hỏi người dùng trước khi tải. Đọc chữ bằng `pdftotext -layout -enc UTF-8`; bản scan thì OCR bằng PyMuPDF với dữ liệu `vie.traineddata` của Tesseract (tessdata_best), và ghi rõ "đọc bằng OCR" khi dẫn.
2. Đọc điều khoản cần dùng và tìm văn bản đã sửa nó (từ khóa "sửa đổi", "thay thế", mục Hiệu lực thi hành).
3. Ghi vào `index.md` và file chủ đề, nguyên văn, kèm ngày tra.
