# Plugin hkd-thue

| Skill | Việc | Cần có trong thư mục đang làm việc |
|---|---|---|
| `nghiep-vu-thue-hkd` | Tra quy định thuế hộ kinh doanh | Không cần gì |
| `viet-test-case-hkd` | Soát câu trả lời AI, viết test case | `bot-eval/` và `hkd2026-docs/03-langfuse-hkd/bot-eval-final/` |
| `cham-diem-bot-hkd` | Chấm lượt chạy bot-eval | Như trên, thêm `.env` của bot-eval để đọc Langfuse |

## Cài

Repo để Private: người cài phải được thêm làm cộng tác viên (Settings → Collaborators) và git trên máy đã đăng nhập GitHub.

Gõ lần lượt từng lệnh trong Claude Code:

```
/plugin marketplace add Hoangthais034/HKD-Thue
```

```
/plugin install hkd-thue@hkd
```

Mở phiên mới để dùng. Kho văn bản trong plugin tra ngày 10/12/2026; luật đổi thì xin bản mới.

## Cho người quản lý

Sửa skill ở thư mục gốc, không sửa bản đã cài. Mỗi lần phát hành thì tăng `version` trong `.claude-plugin/plugin.json`.

Script chấm điểm tìm thư mục chứa `bot-eval` từ thư mục đang đứng trở lên; để chỗ khác thì đặt biến `HKD_ROOT`.
