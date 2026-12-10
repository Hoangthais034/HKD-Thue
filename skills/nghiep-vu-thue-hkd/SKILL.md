---
name: nghiep-vu-thue-hkd
description: Kho kiến thức quy định thuế và pháp luật về hộ kinh doanh (HKD) lấy từ văn bản chính thức, kèm cách trả lời người dân. Dùng khi cần biết quy định đúng về thuế, kê khai, thời hạn, đăng ký, hóa đơn, xử phạt của hộ kinh doanh, khi trả lời câu hỏi của người dân, khi skill khác cần đáp án có căn cứ, hoặc khi cần cập nhật văn bản mới.
---

# Nghiệp vụ thuế hộ kinh doanh

Kho căn cứ nằm trong skill này, bắt đầu từ [references/index.md](references/index.md).

Đọc [quy tắc chung](../quy-tac.md) (nguồn, cách trả lời người dân) trước khi dùng.

## Bổ sung kho

Chỉ sửa kho ở bản gốc của plugin. Đang dùng bản đã cài (nằm trong `.claude/plugins/cache/`) thì sửa sẽ mất khi cập nhật: báo người quản lý plugin.


1. Tìm văn bản (web search) rồi tải bản PDF đã ký từ congbao.chinhphu.vn hoặc vanban.chinhphu.vn. Hỏi người dùng trước khi tải. Đọc chữ bằng `pdftotext -layout -enc UTF-8`; bản scan thì OCR bằng PyMuPDF với dữ liệu `vie.traineddata` của Tesseract (tessdata_best), và ghi rõ "đọc bằng OCR" khi dẫn.
2. Đọc điều khoản cần dùng và tìm văn bản đã sửa nó (từ khóa "sửa đổi", "thay thế", mục Hiệu lực thi hành).
3. Ghi vào `index.md` và file chủ đề, nguyên văn, kèm ngày tra.
