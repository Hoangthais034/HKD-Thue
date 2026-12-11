# Skill soát lỗi AI và viết test case (`hkd:viet-test-case`)

Soát một câu trả lời của AI về thuế hộ kinh doanh, rồi viết test case để bot-eval bắt được lỗi đó ở các lượt chạy sau.

Gọi: dán câu trả lời sai (chữ hoặc ảnh chụp) và bảo soát lỗi, hoặc gõ `/hkd:viet-test-case <yêu cầu>`.

## Skill làm thế nào

1. **Nạp nghiệp vụ**: gọi skill `nghiep-vu-thue`, đọc kho văn bản và danh sách lỗi AI đã gặp. Chủ đề chưa có trong kho thì bổ sung kho trước.
2. **Soát câu trả lời**: tách thành từng ý kiểm được (ngày, số tiền, mẫu tờ khai, điều khoản dẫn, thứ trong tuần), kể cả ý phụ. Ghi theo bảng: AI trả lời (trích nguyên văn) | Đúng | Căn cứ.
3. **Ghi lỗi mới** vào `references/loi-ai-da-gap.md`.
4. **Viết test case**: khoảng 10 câu cho mỗi lỗi, nối vào cuối `hkd-loi-nhom-cbt.xlsx` trong `bot-eval-final`.
5. **Kiểm tra**: chạy `sua_cach_cham.py --kiem-tra`, rồi thử chấm đáp án mẫu (phải Đạt) và câu trả lời sai đã gặp (phải Trượt).

```mermaid
flowchart TD
    IN["Câu trả lời sai của AI<br/>(chữ hoặc ảnh chụp)"] --> N["1. Nạp nghiệp vụ<br/>skill nghiep-vu-thue<br/>+ loi-ai-da-gap.md"]
    N --> H{"Kho có căn cứ?"}
    H -->|"Không"| B["Bổ sung kho trước"]
    B --> S
    H -->|"Có"| S["2. Soát từng ý<br/>AI trả lời / Đúng / Căn cứ"]
    S --> L["3. Ghi lỗi mới<br/>loi-ai-da-gap.md"]
    L --> V["4. Viết ~10 test case<br/>nối cuối hkd-loi-nhom-cbt.xlsx"]
    V --> K["5. Kiểm tra<br/>sua_cach_cham.py --kiem-tra"]
    K --> T{"Đáp án mẫu Đạt,<br/>câu sai Trượt?"}
    T -->|"Có"| OK["Xong"]
    T -->|"Không"| V
```

## Một test case gồm

| Cột | Viết thế nào |
|---|---|
| `question` | Câu hỏi kiểu người dân, không chứa sẵn đáp án (trừ câu bẫy) |
| `group` | Tên lỗi, ví dụ `xu_phat_cham_nop` |
| `keywords` | Ý bắt buộc cách nhau `;`, cách viết thay thế cách nhau `\|`. Số tiền viết kèm đơn vị (`700.000 đồng`), vì bot-eval bỏ dấu chấm khi so nên `700.000` khớp cả trong `7.000.000` |
| `forbidden` | Chỉ cụm sai cụ thể (`30/01/2027`). Không cấm cụm mà câu đúng cũng có thể chứa, kể cả ở dạng phủ định |
| `expected_answer` | Câu trả lời đúng, có căn cứ từ kho; phải tự đạt `keywords` và không dính `forbidden`. Không có căn cứ thì ghi `[CẦN XÁC MINH]` |

Nên có đủ các kiểu: câu gốc đã làm AI sai, cách hỏi khác, trường hợp lân cận (tháng khác, mới ra kinh doanh), mốc ranh giới (trùng ngày nghỉ, đúng ngưỡng doanh thu), hội thoại nhiều lượt có người dùng nói sai.

Không sửa câu hỏi và đáp án mẫu đã có trong bộ test; câu mới chỉ nối vào cuối file.

## File đi kèm

- `references/loi-ai-da-gap.md`: lỗi AI đã gặp theo nhóm, kèm đáp án đúng và căn cứ; cuối file có các chỗ bot nói đúng, không được bắt lỗi.
