# CodeKingdom

Web game ôn Python và SQL. Backend FastAPI, frontend Next.js xuất file tĩnh, chung một repo. Cách chạy nằm ở
`README.md`, thiết kế game ở `docs/game-design.md`.

## Bắt buộc trước khi viết code

Đọc **toàn bộ** file quy tắc của phần sắp sửa. Sửa cả hai phần thì đọc cả hai. Trong Claude Code, đọc bằng công cụ
Read; đọc bằng `cat` thì hook không ghi nhận.

| Sửa trong | Đọc |
|---|---|
| `backend/` | `rules/backend.md` |
| `frontend/` | `rules/frontend.md` |

## Bắt buộc sau khi xong một chức năng

1. Chạy các lệnh kiểm tra ở mục 8 của file quy tắc.
2. Đọc lại diff, đối chiếu quy tắc, sửa hết vi phạm.
3. Báo cáo: quy tắc nào từng bị vi phạm và đã sửa, test nào chưa chạy được.

## Bắt buộc trước khi commit

Chỉ commit khi người dùng yêu cầu. Đọc toàn bộ `rules/commit.md` trước khi commit; hook không kiểm tra bước này.

## Không lách luật

Không sửa `rules/`, `.claude/` hay cấu hình lint để hết báo lỗi. Thấy quy tắc sai thì hỏi người dùng.

Claude Code có hook tự động chặn nếu bỏ qua việc đọc quy tắc code hoặc kiểm tra sau khi xong chức năng. Công cụ AI khác phải tự tuân thủ.
