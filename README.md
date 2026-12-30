# CodeKingdom

Web game ôn Python và SQL: trả lời câu hỏi để xây thành trì. Thiết kế đầy đủ nằm ở
[docs/game-design.md](docs/game-design.md).

## Cần cài

[uv](https://docs.astral.sh/uv/getting-started/installation/), Node.js 22.13 trở lên, pnpm 11 và Docker.

## Chạy trên máy

```bash
docker compose up -d

cd backend
uv sync
uv run alembic upgrade head
uv run python -m codekingdom.services.content.question_bank   # nạp câu hỏi
uv run uvicorn codekingdom.api.app:app --reload
```

Mở terminal thứ hai:

```bash
cd frontend
pnpm install
pnpm dev          # dùng backend thật
pnpm dev:mock     # dùng API giả, không cần backend hay Docker
```

Game ở http://localhost:3000, tài liệu API ở http://localhost:8000/api/docs.

Cách đưa game lên máy chủ nằm ở [docs/deploy.md](docs/deploy.md).

## Kiểm tra trước khi tạo pull request

```bash
cd backend
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run lint-imports
TEST_DATABASE_URL=postgresql+psycopg://codekingdom:codekingdom@localhost:5434/codekingdom_test uv run pytest

cd ../frontend
pnpm lint && pnpm typecheck && pnpm test && pnpm build
```

Không đặt `TEST_DATABASE_URL` thì các test cần database bị bỏ qua. CI luôn chạy đủ.

Trên PowerShell, đặt biến bằng `$env:TEST_DATABASE_URL = "..."` rồi chạy `uv run pytest`.

## Khi đổi API

Sửa `backend/src/codekingdom/api/`, rồi sinh lại hai file sau và commit cùng nhau:

```bash
cd backend && uv run python -m codekingdom.api.export_openapi
cd ../frontend && pnpm gen:api
```

## Khi thêm hoặc sửa câu hỏi

Mỗi dòng trong `backend/content/questions/*.jsonl` là một câu, khuôn dạng ở `services/content/question_records.py`. Sửa xong
thì chạy lại lệnh nạp ở trên. Database được đưa về đúng nội dung các file: câu bị xóa khỏi file sẽ ngừng xuất hiện.

- Không đổi `key` của câu đã có, vì lượt trả lời cũ gắn với nó.
- Đáp án của câu đoán output phải lấy từ kết quả chạy thật.

Xem các câu bị người chơi báo lỗi:

```bash
docker compose exec postgres psql -U codekingdom -c "SELECT q.prompt, q.code, r.reason, r.reported_at
  FROM question_reports r JOIN questions q ON q.id = r.question_id ORDER BY r.reported_at DESC LIMIT 50"
```

## Quy tắc code

Đọc [rules/backend.md](rules/backend.md) hoặc [rules/frontend.md](rules/frontend.md) trước khi sửa phần tương ứng.
Đọc [rules/commit.md](rules/commit.md) trước khi commit.

Khi dùng Claude Code, mở nó tại thư mục gốc của repo để hook chạy. Hook sẽ:

- chặn việc sửa code khi AI chưa đọc file quy tắc;
- chạy kiểm tra và yêu cầu AI tự review mỗi khi xong một chức năng;
- hỏi bạn trước khi AI sửa quy tắc, hook hoặc cấu hình lint.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `backend/src/codekingdom/core` | Luật game, Python thuần. Hàm nhận `now` thay vì tự lấy giờ |
| `backend/src/codekingdom/db` | Bảng dữ liệu và kết nối |
| `backend/src/codekingdom/services` | Mỗi thao tác của người chơi: khóa dòng, áp luật, commit |
| `backend/src/codekingdom/api` | Route và khuôn dạng JSON, không chứa luật game |
| `frontend/src/app` | Trang Next.js, ghép các màn hình lại. Build ra file tĩnh, không có server Node |
| `frontend/src/features` | Mỗi màn hình một thư mục |
| `frontend/src/mocks` | API giả |

`import-linter` chặn việc gọi ngược từ lớp dưới lên lớp trên.
