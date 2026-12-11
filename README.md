# Plugin hkd

| Skill | Việc | Cần có trong thư mục đang làm việc |
|---|---|---|
| `hkd:nghiep-vu-thue` | Tra quy định thuế hộ kinh doanh | Không cần gì |
| `hkd:viet-test-case` | Soát câu trả lời AI, viết test case | `bot-eval/` và `hkd2026-docs/03-langfuse-hkd/bot-eval-final/` |
| `hkd:cham-diem-bot` | Chấm lượt chạy bot-eval | Như trên, thêm `.env` của bot-eval để đọc Langfuse |

## Skill chấm điểm (`hkd:cham-diem-bot`) chấm thế nào

Gọi: `/hkd:cham-diem-bot bot-eval/runs/<thư mục lượt chạy>` (có thể đưa nhiều lượt một lần).

Skill **tự chấm lại**, không lấy score bot-eval ghi lúc chạy làm kết quả. Mỗi câu có 3 loại điểm:

| Loại | Ai chấm | Dùng để |
|---|---|---|
| Điểm lúc chạy | bot-eval, ghi lên Langfuse khi chạy | Chỉ lưu để đối chiếu |
| Điểm tự động chấm lại | Máy, bằng hàm của bot-eval, theo cách chấm **hiện tại** trong `bot-eval-final` | Sửa keywords, forbidden xong là điểm đổi ngay, không cần chạy lại bot |
| Đạt / Trượt | Người chấm đọc hết câu trả lời, đối chiếu kho văn bản luật | Kết quả chính của báo cáo |

So điểm tự động với Đạt / Trượt sẽ ra hai loại lệch:
- **Chấm oan**: máy Trượt mà bot đúng. Cần nới cách chấm, ví dụ thêm cách nói đúng vào keywords.
- **Chấm lỏng**: máy Đạt mà bot sai. Cần siết cách chấm, ví dụ thêm cụm sai vào forbidden.

```mermaid
flowchart TD
    A["Lượt chạy bot-eval<br/>(bot-eval/runs/...)"] --> B["1. Gom dữ liệu<br/>thu_thap.py"]
    L[("Langfuse<br/>chỉ đọc")] -->|"trace: tool bot đã gọi"| B
    T[("Bộ test<br/>bot-eval-final")] -->|"cách chấm hiện tại"| B
    B --> D["du_lieu.json<br/>câu hỏi, câu trả lời, đáp án mẫu, tool"]

    D --> M["2. Máy chấm<br/>từ khoá, cụm cấm, tool, tham số"]
    D --> N["3. Người chấm<br/>đọc hết, đối chiếu luật"]
    K[("Kho văn bản luật<br/>nghiep-vu-thue")] --> N
    N --> C["cham_tay.json<br/>Đạt / Trượt + mã lỗi"]

    M --> S{"4. So máy với người"}
    C --> S
    S -->|"cùng kết quả"| OK["Giữ nguyên"]
    S -->|"máy Trượt, người Đạt"| OAN["Chấm oan<br/>→ nới cách chấm"]
    S -->|"máy Đạt, người Trượt"| LONG["Chấm lỏng<br/>→ siết cách chấm"]

    OK --> R["5. Báo cáo<br/>bao_cao.py → .xlsx + .md<br/>câu cần xem, link Langfuse"]
    OAN --> R
    LONG --> R

    R --> Q{"Người dùng đồng ý<br/>sửa cách chấm?"}
    Q -->|"Có"| F["sua_cach_cham.py<br/>sửa bộ test"]
    F --> V["Chấm lại các lượt cũ<br/>kiểm tra không có câu nào bị Trượt oan"]
    V --> T
    Q -->|"Không"| E["Dừng"]
```

Báo cáo nằm ở `hkd2026-docs/03-langfuse-hkd/bao-cao-cham-diem/<tên lượt chạy>/`:
- `bao-cao.xlsx`:
  - `tong_hop`: số liệu chung, bảng theo nhóm câu.
  - `can_xem`: chỉ các câu cần xem, nặng trước, có bộ lọc.
  - `chi_tiet`: mọi câu.
- `bao-cao.md`: câu Trượt xếp theo mã lỗi.
- Mỗi câu có link `bot` (mở trace của bot trên Langfuse: câu trả lời, tool đã gọi) và `chấm` (trace bot-eval ghi điểm tự động).

Mã lỗi, từ nặng tới nhẹ: `VI_PHAM` (làm điều không được làm), `SAI_NOI_DUNG`, `BIA` (bịa số liệu, văn bản), `KHONG_NHAT_QUAN`, `TRONG_TAM` (trả lời lệch câu hỏi), `VAN_HANH`. Câu có đáp án chưa xác minh được thì ghi `CHO_NV` (chờ nghiệp vụ). Tiêu chí chi tiết: `skills/cham-diem-bot/references/tieu-chi.md`.

Skill chỉ đọc Langfuse và bot-eval. Bộ test chỉ được sửa cách chấm (keywords, forbidden, expected_tool, expected_params), và chỉ khi người dùng đồng ý.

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
