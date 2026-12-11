# Plugin hkd

| Skill | Việc | Cần có trong thư mục đang làm việc | Đọc thêm |
|---|---|---|---|
| `hkd:nghiep-vu-thue` | Kho quy định thuế hộ kinh doanh, nền để kiểm tra bot và sinh câu hỏi | Không cần gì | [README](skills/nghiep-vu-thue/README.md) |
| `hkd:viet-test-case` | Soát câu trả lời AI; viết test case từ lỗi AI hoặc sinh câu hỏi sâu từ kho | `bot-eval/` và `hkd2026-docs/03-langfuse-hkd/bot-eval-final/` | [README](skills/viet-test-case/README.md) |
| `hkd:cham-diem-bot` | Chấm lượt chạy bot-eval | Như trên, thêm `.env` của bot-eval để đọc Langfuse | [README](skills/cham-diem-bot/README.md) |

`nghiep-vu-thue` là nền: kho quy định thuế lấy từ văn bản chính thức. Hai skill còn lại (và các bot khác) dựa vào kho này để làm hai việc:

- **Kiểm tra bot**: soát câu hỏi và câu trả lời của bot xem có đúng luật không (`viet-test-case` soát từng câu, `cham-diem-bot` chấm cả lượt chạy).
- **Sinh câu hỏi sâu hơn**: từ quy định trong kho, viết thêm câu hỏi khó (trường hợp lân cận, mốc ranh giới, hội thoại nhiều lượt) để thử cách bot trả lời (`viet-test-case`).

```mermaid
flowchart TD
    K["nghiep-vu-thue<br/>kho quy định thuế<br/>(nền cho mọi việc)"]

    K -->|"đáp án có căn cứ"| CHECK["Kiểm tra bot<br/>câu hỏi + câu trả lời đúng luật chưa"]
    K -->|"quy định, mốc, ngưỡng"| GEN["Sinh câu hỏi sâu hơn<br/>trường hợp khó để thử bot"]

    CHECK --> V1["viet-test-case<br/>soát từng câu trả lời"]
    CHECK --> C["cham-diem-bot<br/>chấm cả lượt chạy"]
    GEN --> V2["viet-test-case<br/>viết câu test mới"]

    V1 -->|"lỗi AI mới thành câu test"| T[("bộ test<br/>bot-eval-final")]
    V2 --> T
    T --> E["bot-eval chạy bot"]
    E --> C
    C -->|"câu bot sai"| V1
    C -->|"sửa cách chấm<br/>(khi được đồng ý)"| T
```

## Cài

Repo để Private: người cài phải được thêm làm cộng tác viên (Settings → Collaborators) và git trên máy đã đăng nhập GitHub.

Gõ lần lượt từng lệnh trong Claude Code:

```
/plugin marketplace add Hoangthais034/HKD-Thue
```

```
/plugin install hkd@hkd
```

Mở phiên mới để dùng. Kho văn bản trong plugin tra ngày 10/12/2026; luật đổi thì xin bản mới.

## Cài từ file zip

Dùng khi bạn được gửi file zip, không cần tài khoản GitHub.

1. Giải nén vào một thư mục cố định, ví dụ `C:\plugins\HKD-Thue-main`. Đừng xoá hay đổi chỗ thư mục này sau khi cài.
2. Trong Claude Code, gõ lệnh sau, thay đường dẫn bằng thư mục vừa giải nén (thư mục có chứa `.claude-plugin`):

```
/plugin marketplace add C:\plugins\HKD-Thue-main
```

3. Gõ tiếp:

```
/plugin install hkd@hkd
```

4. Mở phiên mới để dùng.

Có bản zip mới thì xoá nội dung thư mục cũ, giải nén bản mới vào đúng chỗ đó, rồi gõ `/plugin marketplace update hkd` và `/plugin update hkd@hkd`.

Chỉ muốn dùng thử một lần, không cài: mở Claude Code bằng lệnh `claude --plugin-dir C:\Downloads\HKD-Thue-main.zip`. Không cần giải nén, plugin chỉ có trong phiên đó.

## Cho người quản lý

Sửa skill ở thư mục gốc, không sửa bản đã cài. Sửa xong thì commit và đẩy lên GitHub; người đã cài gõ `/plugin marketplace update hkd` rồi `/plugin update hkd@hkd`.

Script chấm điểm tìm thư mục chứa `bot-eval` từ thư mục đang đứng trở lên; để chỗ khác thì đặt biến `HKD_ROOT`.
