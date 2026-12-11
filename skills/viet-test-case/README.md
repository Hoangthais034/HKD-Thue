# Skill soát lỗi AI và viết test case (`hkd:viet-test-case`)

Dựa vào kho của skill `nghiep-vu-thue`, skill này làm hai việc:

- **Soát câu trả lời của bot**: kiểm từng ý so với luật, lỗi tìm được thành câu test để bot-eval bắt lại ở các lượt sau.
- **Sinh câu hỏi sâu hơn**: từ quy định trong kho, viết câu hỏi khó hơn (trường hợp lân cận, mốc ranh giới, hội thoại nhiều lượt, người dùng nói sai) để thử cách bot trả lời, kể cả khi bot chưa sai lần nào.

Gọi: dán câu trả lời sai (chữ hoặc ảnh chụp) và bảo soát lỗi; hoặc bảo "viết thêm câu hỏi sâu về <chủ đề>"; hoặc gõ `/hkd:viet-test-case <yêu cầu>`.

## Skill làm thế nào

1. **Nạp nghiệp vụ**: gọi skill `nghiep-vu-thue`, đọc kho văn bản và danh sách lỗi AI đã gặp. Chủ đề chưa có trong kho thì bổ sung kho trước.
2. Tuỳ việc:
   - **Soát câu trả lời**: tách thành từng ý kiểm được (ngày, số tiền, mẫu tờ khai, điều khoản dẫn, thứ trong tuần), kể cả ý phụ. Ghi theo bảng: AI trả lời (trích nguyên văn) | Đúng | Căn cứ. Lỗi mới ghi vào `references/loi-ai-da-gap.md`.
   - **Sinh câu hỏi sâu**: chọn quy định trong kho (ngưỡng, thuế suất, thời hạn, ngoại lệ), rồi đặt câu hỏi ở chỗ dễ sai: sát ngưỡng, trùng ngày nghỉ, nhiều ngành, mới ra kinh doanh, người dùng khẳng định sai.
3. **Viết test case**: khoảng 10 câu cho mỗi lỗi hoặc mỗi chủ đề, nối vào cuối file trong `bot-eval-final`. Đáp án mẫu lấy từ kho, có dẫn Điều, khoản.
4. **Kiểm tra**: chạy `sua_cach_cham.py --kiem-tra`, rồi thử chấm đáp án mẫu (phải Đạt) và câu trả lời sai đã gặp (phải Trượt).

```mermaid
flowchart TD
    K[("nghiep-vu-thue<br/>kho quy định")] --> N["1. Nạp nghiệp vụ<br/>kho + loi-ai-da-gap.md"]
    N --> W{"Việc gì?"}

    W -->|"có câu trả lời của bot"| S["2a. Soát từng ý<br/>AI trả lời / Đúng / Căn cứ"]
    S --> L["Ghi lỗi mới<br/>loi-ai-da-gap.md"]

    W -->|"muốn thử bot sâu hơn"| G["2b. Sinh câu hỏi sâu<br/>sát ngưỡng, ngày nghỉ, nhiều ngành,<br/>người dùng nói sai"]

    L --> V["3. Viết test case<br/>đáp án mẫu dẫn Điều, khoản"]
    G --> V
    V --> T[("bộ test<br/>bot-eval-final")]
    T --> CK["4. Kiểm tra<br/>sua_cach_cham.py --kiem-tra"]
    CK --> OK{"Đáp án mẫu Đạt,<br/>câu sai Trượt?"}
    OK -->|"Có"| D["Xong, chờ bot-eval chạy"]
    OK -->|"Không"| V
```

## Một test case gồm

| Cột | Viết thế nào |
|---|---|
| `question` | Câu hỏi kiểu người dân, không chứa sẵn đáp án (trừ câu bẫy) |
| `group` | Tên lỗi hoặc chủ đề câu hỏi sâu, ví dụ `xu_phat_cham_nop` |
| `keywords` | Ý bắt buộc cách nhau `;`, cách viết thay thế cách nhau `\|`. Số tiền viết kèm đơn vị (`700.000 đồng`), vì bot-eval bỏ dấu chấm khi so nên `700.000` khớp cả trong `7.000.000` |
| `forbidden` | Chỉ cụm sai cụ thể (`30/01/2027`). Không cấm cụm mà câu đúng cũng có thể chứa, kể cả ở dạng phủ định |
| `expected_answer` | Câu trả lời đúng, có căn cứ từ kho; phải tự đạt `keywords` và không dính `forbidden`. Không có căn cứ thì ghi `[CẦN XÁC MINH]` |

Nên có đủ các kiểu: câu gốc đã làm AI sai, cách hỏi khác, trường hợp lân cận (tháng khác, mới ra kinh doanh), mốc ranh giới (trùng ngày nghỉ, đúng ngưỡng doanh thu), hội thoại nhiều lượt có người dùng nói sai.

Không sửa câu hỏi và đáp án mẫu đã có trong bộ test; câu mới chỉ nối vào cuối file.

## File đi kèm

- `references/loi-ai-da-gap.md`: lỗi AI đã gặp theo nhóm, kèm đáp án đúng và căn cứ; cuối file có các chỗ bot nói đúng, không được bắt lỗi.
