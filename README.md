# Plugin hkd

| Skill | Việc | Cần có trong thư mục đang làm việc | Đọc thêm |
|---|---|---|---|
| `hkd:nghiep-vu-thue` | Tra quy định thuế hộ kinh doanh | Không cần gì | [README](skills/nghiep-vu-thue/README.md) |
| `hkd:viet-test-case` | Soát câu trả lời AI, viết test case | `bot-eval/` và `hkd2026-docs/03-langfuse-hkd/bot-eval-final/` | [README](skills/viet-test-case/README.md) |
| `hkd:cham-diem-bot` | Chấm lượt chạy bot-eval | Như trên, thêm `.env` của bot-eval để đọc Langfuse | [README](skills/cham-diem-bot/README.md) |

Ba skill nối với nhau: `nghiep-vu-thue` giữ đáp án đúng; `viet-test-case` dùng nó để soát lỗi AI và viết câu test; `cham-diem-bot` chấm bot bằng bộ test đó và đề xuất sửa cách chấm.

```mermaid
flowchart LR
    K["nghiep-vu-thue<br/>kho văn bản luật"] -->|"đáp án có căn cứ"| V["viet-test-case<br/>soát lỗi AI, viết test"]
    K -->|"đối chiếu khi chấm tay"| C["cham-diem-bot<br/>chấm lượt chạy"]
    V -->|"câu test mới"| T[("bộ test<br/>bot-eval-final")]
    T --> E["bot-eval chạy bot"]
    E --> C
    C -->|"lỗi AI mới"| V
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

## Cho người quản lý

Sửa skill ở thư mục gốc, không sửa bản đã cài. Sửa xong thì commit và đẩy lên GitHub; người đã cài gõ `/plugin marketplace update hkd` rồi `/plugin update hkd@hkd`.

Script chấm điểm tìm thư mục chứa `bot-eval` từ thư mục đang đứng trở lên; để chỗ khác thì đặt biến `HKD_ROOT`.
