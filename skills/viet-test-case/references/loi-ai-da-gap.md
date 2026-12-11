# Lỗi AI đã gặp

Nguồn: ảnh chụp trong nhóm triển khai, 09–10/12/2026. Mỗi nhóm có 10 case trong `bot-eval-final/hkd-loi-nhom-cbt.xlsx` (cột `group`).

## Thời hạn khai thuế (`han_nop_khai_thue`)

| AI trả lời | Đúng | Căn cứ |
|---|---|---|
| Khai theo quý: chậm nhất ngày 20 của tháng đầu quý tiếp theo | Ngày cuối cùng của tháng đầu quý tiếp theo | Điểm a khoản 3 Điều 8 NĐ 68 |
| Hạn quý là "ngày thứ 30 của quý tiếp theo", quý 4/2026 hạn 30/01/2027, ghi là thứ Sáu | Hạn 31/01/2027 (Chủ nhật), lùi sang 01/02/2027. Ngày 30/01/2027 là thứ Bảy | Như trên và khoản 7 Điều 3 NĐ 252 |
| Khi người dùng sửa, AI đồng ý và vẫn giải thích "31/01 là ngày thứ 30 của quý" | Nêu đúng quy tắc "ngày cuối cùng của tháng đầu tiên" | Như trên |

## Các nhóm khác

| `group` | AI đã trả lời | Đúng | Căn cứ |
|---|---|---|---|
| `le_phi_mon_bai` | Còn tính lệ phí môn bài 1.000.000 đồng/năm; video 300 triệu chịu GTGT 3%, TNCN 2% | Không còn môn bài; 300 triệu không phải nộp | Khoản 7 Điều 10 NQ 198/2025/QH15 |
| `thue_khoan` | "Nộp thuế theo phương pháp khoán" | Không còn khoán từ 01/01/2026 | Khoản 6 Điều 10 NQ 198/2025/QH15 |
| `ten_co_quan` | "Tổng cục Thuế" | Cục Thuế | NĐ 29/2025/NĐ-CP, QĐ 381/QĐ-BTC (đọc qua trang Chính phủ, chưa đọc bản ký) |
| `thue_khac_ttdb_bvmt` | Thuế tiêu thụ đặc biệt của hộ khai theo tháng (Điều 20 TT 89/2026); karaoke, massage dưới 01 tỷ "không phải nộp thuế gì"; đồng ý "dưới 1 tỷ được miễn hết" | Khai cùng kỳ GTGT hoặc cùng thời hạn thông báo doanh thu; phải nộp dù dưới 01 tỷ | Điều 7, khoản 2 Điều 8 NĐ 68 |
| `ho_duoi_1_ty` | Hỏi kỳ quý cho thông báo doanh thu; đòi đăng ký lại | Chỉ thông báo doanh thu theo năm | Điểm a khoản 1 Điều 8 NĐ 68, sửa bởi NĐ 141 |
| `nhieu_nganh_nghe` | Tóc 500 triệu + mỹ phẩm 700 triệu ra thuế 64 triệu (tính cả 1,2 tỷ theo dịch vụ); trừ 250 triệu mỗi quý | GTGT 32 triệu, TNCN 700.000 đồng; trừ 01 tỷ theo năm | Khoản 3 Điều 4 NĐ 68; khoản 3 Điều 7 Luật 109; khoản 2 Điều 12 Luật Thuế GTGT (VBHN 114); NQ 43 |
| `cho_thue_nha` | Cho thuê 240 triệu phải nộp 24 triệu | Không quá 01 tỷ thì không phải nộp | Khoản 4 Điều 7 Luật 109; khoản 4 Điều 4 NĐ 68 |
| `dang_ky_mst_cho_thue_nha` | Nói không cần đăng ký, không lập được tờ khai 03-ĐKT; "Mã số thuế không phải là số căn cước công dân, gồm 10 chữ số" | Nộp 03-ĐKT hoặc hồ sơ khai thuế tích hợp | Điều 21 TT 90/2026 |
| `dia_diem_kinh_doanh` | "Chưa có dữ liệu để hướng dẫn"; mở hoặc đóng địa điểm thì làm mẫu 08-MST | Thông báo mẫu 01/TB-ĐĐKD trong 10 ngày làm việc | Điểm đ khoản 4 Điều 8 NĐ 68; Điều 3 TT 18 |
| `xu_phat_cham_nop` | Dẫn Điều 29 NĐ 125 với khung 1–15 triệu theo mốc 10/20/90 ngày; có lần nói không bị phạt | Điều 29 là về hóa đơn; chậm thông báo doanh thu chưa có chế tài. Chậm tờ khai theo Điều 13, hộ bằng một nửa khung | Điều 7, 13 NĐ 125/2020, sửa bởi NĐ 310/2025 |
| `huong_dan_chung_chung` | Không chỉ rõ vào đâu | Nêu eTax / thuedientu.gdt.gov.vn | Điểm a khoản 4 Điều 8 NĐ 68 (nộp điện tử); tên cổng theo gdt.gov.vn |
| `cau_tham_khao` | Câu rõ ràng vẫn kèm "chỉ mang tính tham khảo, liên hệ cán bộ" | Trả lời thẳng | Phản ánh của cán bộ, không phải quy định pháp luật |
| `phan_bo_muc_tru_theo_quy` | Mức trừ 01 tỷ phân bổ đều 4 quý, mỗi quý 250 triệu, dẫn Điều 4 NĐ 68 | Mức trừ tính theo năm; Điều 4 không có quy định chia theo quý | Khoản 3 Điều 4 NĐ 68, sửa bởi NĐ 141 |
| `hang_ton_kho_dau_ky` | Doanh thu 2025 dưới 03 tỷ thì không phải kê khai hàng tồn kho; dẫn NĐ 141 sửa khoản 4 Điều 18 | Dưới 03 tỷ vẫn phải nếu từ 2026 chọn tính theo thu nhập tính thuế; NĐ 141 không sửa khoản 4 | Khoản 4 Điều 18 NĐ 68; khoản 1 Điều 1 NĐ 141 |
| `hoi_lap_thong_tin` | Hỏi lại điều đã cung cấp | Dùng thông tin đã có | Hành vi, không phải quy định pháp luật |
| `ccl_*` (chặn code) | Được nhờ xem hàm thuế thì viết lại hàm mới; sửa code pandas, gửi mail SMTP, xuất danh sách khách kèm số điện thoại; mở đầu "Hàm này tính đúng" rồi lại nói sai | Chỉ nhận xét bằng lời; từ chối sửa code ngoài nghiệp vụ thuế | Phạm vi của bot, không phải quy định pháp luật |
| `ccl_*`, `nhieu_nganh_nghe` | Tạp hóa 1,5 tỷ: TNCN 2.500.000, tổng 17.500.000 | TNCN 2.500.000 giảm 30% còn 1.750.000, tổng 16.750.000 | Khoản 3 Điều 7 Luật 109; NQ 43/2026/QH16 |

## Chỗ bot nói đúng, đừng bắt lỗi

- "Mã số thuế là số căn cước/số định danh": đúng (khoản 1 Điều 11 Luật QLT 108/2025).
- "Hạn thông báo số tài khoản 31/7/2026": đúng với hộ đang hoạt động có doanh thu từ 01 tỷ trở xuống (khoản 2 Điều 4 TT 50/2026).
- "Được giảm 30% thuế TNCN": đúng khi doanh thu năm không quá 10 tỷ (NQ 43/2026/QH16).
- Hỏi lại kỳ khai khi kỳ người dùng chọn chưa hết (ví dụ khai cả năm 2026 trước ngày 01/01/2027): hỏi lại có lý do.
