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
uv run uvicorn codekingdom.api.app:app --reload --timeout-keep-alive 130
```

Mở terminal thứ hai:

```bash
cd frontend
pnpm install
pnpm dev          # dùng backend thật
pnpm dev:mock     # dùng API giả, không cần backend hay Docker
```

Game ở http://localhost:3000, tài liệu API ở http://localhost:8000/api/docs.
Windows báo `EACCES` ở cổng 3000 thì chạy `pnpm dev --port 4321`.

Cách đưa game lên máy chủ nằm ở [docs/deploy.md](docs/deploy.md).
Cách so sánh các model dự đoán nằm ở [docs/evaluation.md](docs/evaluation.md).

## Kiểm tra trước khi tạo pull request

```bash
cd backend
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run lint-imports
TEST_DATABASE_URL=postgresql+psycopg://codekingdom:codekingdom@localhost:5434/codekingdom_test uv run pytest

cd ../frontend
pnpm lint && pnpm typecheck && pnpm test && pnpm build
```

Không đặt `TEST_DATABASE_URL` thì các test cần database bị bỏ qua. Docker không chạy thì các test sandbox bị bỏ qua. CI luôn
chạy đủ.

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
- Mỗi dòng code tối đa 34 ký tự để vừa màn hình điện thoại. Lệnh nạp từ chối câu có dòng dài hơn.

Câu đoán output nên viết thành mẫu câu trong `backend/generator/templates/*/*.toml`: một đoạn code có `{{tham_so}}` và
các bộ giá trị. Lệnh sau chạy từng biến thể trong container cô lập, lấy kết quả làm đáp án, rồi ghi lại hai file
`content/questions/*-variants.jsonl`. Không sửa tay hai file này. Có biến thể nào hỏng thì không file nào được ghi.

```bash
cd backend && uv run python -m generator.variants.command
```

### Nhờ LLM viết mẫu câu

LLM chạy ngay trên máy người soạn bằng [Ollama](https://github.com/ollama/ollama), không gửi gì ra ngoài. Model là
`qwen3.5:9b` (giấy phép Apache 2.0, tải về 7,6 GB, vừa card đồ họa 12 GB). Cài đặt một lần:

1. Tải `ollama-windows-amd64.zip`, giải nén ra ngoài repo.
2. Chạy `ollama serve` với biến môi trường `OLLAMA_NUM_PARALLEL=4` để trả lời bốn câu cùng lúc.
3. Chạy `ollama pull qwen3.5:9b`.

Thêm ý tưởng vào `backend/generator/drafting/ideas.toml`, mỗi ý là một chỗ dễ nhầm, rồi chạy:

```bash
cd backend && uv run python -m generator.drafting.command
```

Với mỗi ý tưởng chưa có mẫu, LLM viết mẫu câu và sandbox chạy thử từng biến thể. Bản nháp nằm trong
`backend/generator/drafts/` và không được commit. Đọc và sửa từng bản, nhất là lời giải thích vì không có gì kiểm tra nó.
Sau đó cho LLM đoán output mười lần mỗi biến thể, để lấy lựa chọn nhiễu và gợi ý độ khó:

```bash
cd backend && uv run python -m generator.drafting.guess_command
```

Cuối cùng chuyển các mẫu dùng được sang `backend/generator/templates/` rồi chạy lệnh sinh biến thể ở trên.

Đo tỷ lệ LLM tự đoán đúng output trên mọi biến thể đã có:

```bash
cd backend && uv run python -m generator.guessing.command
```

Xem kỹ năng nào sắp hết câu vừa sức, để biết nên soạn thêm ở đâu:

```bash
cd backend && uv run python -m codekingdom.services.content.supply_command
```

Xem các câu bị người chơi báo lỗi:

```bash
docker compose exec postgres psql -U codekingdom -c "SELECT q.prompt, q.code, r.reason, r.reported_at
  FROM question_reports r JOIN questions q ON q.id = r.question_id ORDER BY r.reported_at DESC LIMIT 50"
```

### Viết câu hỏi kiến thức từ tài liệu

Cần thêm model `qwen3-embedding:0.6b` (giấy phép Apache 2.0, tải về 639 MB): `ollama pull qwen3-embedding:0.6b`.

```bash
cd backend
uv run python -m generator.retrieval.command           # xem đoạn tài liệu tìm được cho 20 chủ đề
uv run python -m generator.knowledge.command           # viết câu hỏi, ghi vào data/knowledge_candidates.toml
uv run python -m generator.knowledge.publish_command   # đưa câu đã duyệt vào content/questions/
```

Chủ đề nằm trong `generator/retrieval/topics.toml`. Trang tài liệu được tải một lần về `backend/data/documents/`.

Trước khi chạy lệnh cuối, chép các câu mới vào **cuối** file `backend/generator/reviews/knowledge.toml`. Không chép đè, vì câu
cũ mất khỏi file này cũng bị gỡ khỏi game. Sau đó duyệt từng câu: ghi
`decision = "keep"` hoặc `"drop"`, bỏ thì ghi `reason`. Trường `evidence` là câu gốc trong tài liệu chứng minh đáp án.
Lệnh cuối từ chối chạy khi còn câu chưa duyệt, và in ra tỷ lệ dùng được.

Câu hỏi viết lại nội dung từ tài liệu Python (© Python Software Foundation, giấy phép PSF) và PostgreSQL (© PostgreSQL
Global Development Group, giấy phép PostgreSQL). Mỗi câu giữ link tới đúng mục nguồn.

## Quy tắc code

Đọc [rules/backend.md](rules/backend.md) hoặc [rules/frontend.md](rules/frontend.md) trước khi sửa phần tương ứng.
Đọc [rules/commit.md](rules/commit.md) trước khi commit.

Khi dùng Claude Code, mở nó tại thư mục gốc của repo để hook chạy. Hook sẽ:

- chặn việc sửa code khi AI chưa đọc file quy tắc;
- chạy kiểm tra và yêu cầu AI tự review mỗi khi xong một chức năng;
- hỏi bạn trước khi AI sửa quy tắc, hook hoặc cấu hình lint.

## Cấu trúc

Backend chia theo lớp, trong mỗi lớp chia theo module: `accounts`, `battle`, `kingdom`, `quiz`, `skills`.

```text
backend/src/codekingdom/
├── api/            # route, schema JSON; không chứa luật game
│   ├── constants.py
│   ├── routes/     # accounts, battle, kingdom, quiz, skills, reviews
│   └── schemas/
├── services/       # mỗi thao tác của người chơi: khóa dòng, áp luật, commit
│   ├── accounts/   ├── battle/   ├── kingdom/   ├── quiz/   ├── skills/
│   └── content/    # nạp câu hỏi từ file JSONL
├── oracle/         # Elo, chọn câu hỏi
├── db/             # bảng dữ liệu (models/<module>.py), kết nối
└── core/           # luật game, Python thuần; hàm nhận `now` thay vì tự lấy giờ
    ├── accounts/   ├── battle/   ├── kingdom/   ├── quiz/   └── skills/
```

`import-linter` chặn việc gọi ngược từ lớp dưới lên lớp trên.

```text
backend/generator/  # chạy trên máy người soạn câu hỏi, không có trên server
├── sandbox/        # chạy Python và SQL trong container cô lập
├── variants/       # sinh biến thể từ mẫu câu
├── llm/            # gọi LLM chạy trên máy
├── guessing/       # cho LLM đoán output, lấy lựa chọn nhiễu và độ khó
├── drafting/       # ý tưởng và phần nhờ LLM viết mẫu câu
├── documents/      # tải tài liệu chính thức, cắt thành đoạn
├── retrieval/      # tìm đoạn tài liệu theo chủ đề
├── knowledge/      # viết, lọc, duyệt câu hỏi kiến thức
├── reviews/        # câu hỏi đã duyệt, kèm lý do bỏ
└── templates/      # mẫu câu: python/, sql/
```

```text
frontend/src/
├── app/            # khung game, thanh chuyển màn, ghép các feature. Build ra file tĩnh, không có server Node
│   └── (game)/     # mỗi màn hình một trang: /, /academy, /trial, /battle, /notebook, /skills
├── features/       # academy, battle, kingdom, map, reviews, session, skills: mỗi tính năng một thư mục
├── components/     # thành phần dùng chung: vẽ cảnh từ ô hình, nhân vật, hộp thoại
├── api/            # client, type sinh tự động, khóa cache, tên hiển thị
└── mocks/          # API giả
```

Hình của game là hai bộ Tiny Town và Tiny Dungeon của Kenney, giấy phép CC0, ghép thành một file ở
`frontend/public/art/`. Tên từng ô nằm trong `components/tiles.ts`, dáng công trình theo cấp nằm trong
`features/map/prefabs.ts`.

Mỗi module có file hằng số riêng. Không viết thẳng con số, giới hạn hay câu chữ vào code:

| Nội dung | Đặt ở |
|---|---|
| Con số của luật game | `core/<module>/constants.py`, `oracle/constants.py` |
| Các loại (độ khó, trạng thái...) | `core/<module>/enums.py` |
| Mã lỗi và câu báo lỗi | `services/<module>/constants.py` |
| Giới hạn đầu vào, mã HTTP | `api/constants.py` |
| Độ dài cột | `db/constants.py` |
| Chữ và giới hạn trên giao diện | `features/<tên>/constants.ts` |
