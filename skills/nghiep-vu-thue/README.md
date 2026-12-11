# Skill tra nghiệp vụ thuế (`hkd:nghiep-vu-thue`)

Kho quy định thuế và pháp luật về hộ kinh doanh, lấy từ văn bản chính thức. Đây là nền cho cả plugin: các skill và bot khác dựa vào kho này để

- **kiểm tra bot**: đối chiếu câu hỏi và câu trả lời của bot với luật (dùng trong `viet-test-case`, `cham-diem-bot`);
- **sinh câu hỏi sâu hơn**: lấy quy định, ngưỡng, mốc thời hạn trong kho làm chất liệu cho câu test khó (dùng trong `viet-test-case`).

Gọi: hỏi thẳng câu về thuế hộ kinh doanh (kê khai, thời hạn, ngưỡng doanh thu, hóa đơn, xử phạt…), hoặc gõ `/hkd:nghiep-vu-thue <câu hỏi>`.

## Skill trả lời thế nào

- Chỉ trả lời theo văn bản đã có trong kho, và dẫn được Điều, khoản cụ thể. Không trả lời từ trí nhớ, vì luật hộ kinh doanh đổi nhiều lần trong năm 2026.
- Nêu thẳng đáp án (ngày, số tiền, mẫu) rồi mới giải thích.
- Câu hỏi thiếu thông tin làm đáp án khác đi (doanh thu năm, khai tháng hay quý) thì hỏi lại đúng thông tin đó, hoặc nêu từng trường hợp.
- Không tìm được căn cứ thì ghi `[CẦN XÁC MINH]`, không đoán.

Trả lời một câu hỏi:

```mermaid
flowchart TD
    Q["Câu hỏi về thuế hộ kinh doanh"] --> I["Tra index.md<br/>văn bản nào điều chỉnh"]
    I --> C["Đọc file chủ đề<br/>quy-dinh-theo-chu-de.md<br/>thoi-han-khai-thue.md"]
    C --> H{"Kho có căn cứ?"}
    H -->|"Có"| A["Trả lời: đáp án trước,<br/>dẫn Điều, khoản"]
    H -->|"Không"| B["Bổ sung kho"]
    B --> S["1. Tìm văn bản,<br/>hỏi người dùng trước khi tải"]
    S --> P["2. Tải bản PDF đã ký từ<br/>congbao / vanban.chinhphu.vn"]
    P --> R["3. Đọc điều khoản,<br/>tìm văn bản đã sửa nó"]
    R --> W["4. Ghi nguyên văn vào kho,<br/>kèm ngày tra"]
    W --> A
    B -.->|"không tìm được"| X["Ghi [CẦN XÁC MINH]"]
```

Kho được dùng ở đâu:

```mermaid
flowchart LR
    K["nghiep-vu-thue<br/>kho quy định"] -->|"đối chiếu"| A["Kiểm tra câu hỏi,<br/>câu trả lời của bot"]
    K -->|"quy định, ngưỡng, mốc"| B["Sinh câu hỏi sâu hơn<br/>để thử bot"]
    K -->|"tra trực tiếp"| C["Trả lời người dùng"]
    A --> X["viet-test-case<br/>cham-diem-bot"]
    B --> Y["viet-test-case"]
```

## Cập nhật văn bản mới

Bảo "kiểm tra kho còn thiếu văn bản nào" là skill tự làm. Script `scripts/van_ban.py` có hai lệnh:

| Lệnh | Việc | Có tải file không |
|---|---|---|
| `python scripts/van_ban.py moi --trang 60` | Quét Công báo, in văn bản liên quan hộ kinh doanh, đánh dấu cái chưa có trong kho | Không |
| `python scripts/van_ban.py tai <link>...` | Tải bản PDF đã ký từ chinhphu.vn, đọc ra chữ | Có, hỏi người dùng trước |

Nội dung chỉ được ghi vào kho sau khi đã đọc điều khoản và kiểm tra văn bản sửa đổi.

## Kho gồm

| File | Nội dung |
|---|---|
| `references/index.md` | Danh sách văn bản đã đọc: số hiệu, hiệu lực, văn bản sửa đổi, link bản gốc, ngày tra |
| `references/quy-dinh-theo-chu-de.md` | Quy định theo chủ đề: ngưỡng doanh thu, thuế suất, đăng ký, địa điểm kinh doanh, xử phạt… |
| `references/thoi-han-khai-thue.md` | Thời hạn khai, nộp thuế và các mốc rơi vào ngày nghỉ |

## Nguồn

- Chỉ dùng bản ký đăng trên congbao.chinhphu.vn hoặc vanban.chinhphu.vn. Bản scan thì đọc bằng OCR và ghi rõ "đọc bằng OCR".
- Blog, báo, thuvienphapluat chỉ dùng để biết có văn bản nào, không dùng làm căn cứ.
- Không lấy đáp án từ câu trả lời của AI.

Sửa kho ở bản gốc của plugin (thư mục `hkd-thue`), không sửa bản đã cài: bản cài bị ghi đè khi cập nhật.
