# Quy tắc code backend

Áp dụng cho mọi file trong `backend/`. Đọc hết file này trước khi sửa code. Khi review, ghi mã quy tắc (ví dụ `BE-12`).

Cột **Máy** cho biết quy tắc được công cụ nào chặn. Quy tắc không có công cụ chặn vẫn bắt buộc, người viết phải tự kiểm.

## 1. Kiến trúc và mẫu thiết kế

Kiến trúc phân lớp, lõi thuần: luật game là hàm thuần ở giữa, database và HTTP nằm ở rìa.

```text
api  ->  services  ->  db  ->  core, oracle
```

| Lớp | Được làm | Không được làm |
|---|---|---|
| `api` | Đọc request, gọi một service, trả schema | Truy vấn, tính thưởng, commit |
| `services` | Khóa dòng, gọi luật, ghi database, commit | Biết về HTTP, cookie, status code |
| `db` | Khai báo bảng và kết nối | Chứa luật game |
| `core`, `oracle` | Tính toán thuần, nhận dữ liệu và trả kết quả | Import framework, đọc giờ, đọc database |

| Mã | Quy tắc | Máy |
|---|---|---|
| BE-01 | Lớp trên chỉ gọi xuống lớp dưới | import-linter |
| BE-02 | `core` và `oracle` không import FastAPI, SQLAlchemy, Pydantic | import-linter |
| BE-03 | Route không import `db` hay SQLAlchemy | import-linter |
| BE-04 | `generator/` và `training/` có thể import `codekingdom`, chiều ngược lại thì không | |

**Mẫu thiết kế dùng trong dự án.** Gặp vấn đề ở cột trái thì dùng đúng mẫu ở cột phải:

| Vấn đề | Mẫu | Ví dụ |
|---|---|---|
| Một thao tác của người chơi chạm nhiều bảng | **Service**: một hàm, một transaction | `services/kingdom/kingdoms.py: upgrade_building` |
| Nhiều cách tính cho cùng một việc | **Strategy** qua `Protocol` | Bộ dự đoán P: Elo, logistic regression |
| Chọn giá trị hoặc hành vi theo loại | **Bảng tra** `dict[Enum, ...]`, không dùng chuỗi `if/elif` | `FIRST_LEVEL_COST` |
| Gói vài giá trị luôn đi cùng nhau | **Value object**: `@dataclass(frozen=True)` | `GoldState` |
| Dữ liệu ra ngoài API | **DTO**: schema Pydantic riêng | `KingdomOut` |
| Gọi LLM, sandbox, dịch vụ ngoài | **Adapter** sau một `Protocol` nhỏ | `generator/` |
| Cần giờ, database, người dùng | **Dependency injection** qua `Depends` | `Now`, `DbSession`, `CurrentUserId` |

**Không dùng:** Repository bọc quanh SQLAlchemy (`Session` đã làm việc đó), Singleton tự viết, service dạng class không có trạng thái, tầng kế thừa để dùng lại code.

## 2. SOLID, áp dụng cụ thể

| Mã | Nguyên tắc | Bắt buộc | Dấu hiệu vi phạm |
|---|---|---|---|
| BE-05 | **S**: một lý do để thay đổi | Một hàm làm một việc, một module một chủ đề | Tên có "and", file `utils.py`, hàm vừa tính vừa ghi database |
| BE-06 | **O**: mở để thêm, đóng để sửa | Thêm loại mới bằng cách thêm vào bảng tra hoặc thêm một Strategy | Thêm độ khó mà phải sửa `if` ở nhiều file |
| BE-07 | **L**: bản thay thế giữ đúng cam kết | Mọi bản cài đặt của một `Protocol` cùng kiểu trả về, cùng khoảng giá trị, cùng lỗi ném ra | Nơi gọi phải `isinstance`, bản con ném `NotImplementedError` |
| BE-08 | **I**: giao diện nhỏ | `Protocol` chỉ có phương thức mà nơi gọi thật sự dùng | Bản cài đặt để trống phương thức |
| BE-09 | **D**: phụ thuộc vào thứ trừu tượng | Giờ, số ngẫu nhiên, LLM, sandbox truyền từ ngoài vào | Hàm luật game tự tạo client hoặc tự lấy giờ |

**BE-10. Không trừu tượng hóa sớm.** Chỉ tạo `Protocol` khi đã có hai bản cài đặt thật, hoặc khi cần thay một dịch vụ bên ngoài trong test. Chỉ gộp code lặp khi nó lặp lần thứ ba và đổi vì cùng một lý do. SOLID không phải lý do để thêm lớp trung gian.

```python
# Đúng: thêm model mới không phải sửa nơi chọn câu hỏi.
class Predictor(Protocol):
    def probability(self, skill: float, difficulty: float) -> float: ...

def pick_question(candidates: Sequence[Candidate], predictor: Predictor) -> Candidate: ...
```

## 3. Viết hàm và đặt tên

| Mã | Quy tắc | Máy |
|---|---|---|
| BE-11 | Mọi hàm trong `src/` có kiểu đầy đủ, qua `mypy --strict`. Không dùng `Any` để né lỗi | mypy |
| BE-12 | Không gọi `datetime.now()` ngoài `api/deps.py`. Nhận `now` làm tham số, luôn có múi giờ | Ruff |
| BE-13 | Không gọi hàm của module `random`. Nhận một `random.Random` làm tham số | Ruff |
| BE-14 | Hàm tối đa 5 tham số, độ phức tạp tối đa 8 | Ruff |
| BE-15 | File tối đa 300 dòng | pytest |
| BE-16 | Thoát sớm thay vì lồng `if`. Lồng tối đa 3 tầng | |
| BE-17 | Tên nói mục đích. Tên trả về bool bắt đầu bằng `is_`, `has_`, `can_`. Không viết tắt | |
| BE-18 | Con số của luật game là hằng số có tên trong `core/` hoặc `oracle/` | |
| BE-19 | Tên trong code bằng tiếng Anh. Chú thích và thông báo cho người chơi bằng tiếng Việt có dấu | |
| BE-20 | Chú thích giải thích **vì sao**. Không diễn lại code, không để code đã tắt | |
| BE-42 | Giới hạn, con số có ý nghĩa và câu chữ nằm trong `constants.py`, enum trong `enums.py` của từng module. Không viết thẳng vào hàm, schema hay docstring | |
| BE-43 | Mỗi lớp chia theo module (`accounts`, `kingdom`, `quiz`, `skills`...): thư mục riêng trong `core` và `services`, file riêng trong `db/models`, `api/routes` và `api/schemas`. Ở gốc của lớp chỉ để thứ dùng chung cho cả lớp, như `errors.py` | |

## 4. Database và transaction

| Mã | Quy tắc |
|---|---|
| BE-21 | Đổi vàng, combo, cấp công trình thì phải khóa dòng `kingdoms` bằng `with_for_update=True` **và** `populate_existing=True` |
| BE-22 | Cần khóa nhiều dòng thì theo thứ tự cố định: `attempts` trước, `kingdoms` sau. Sai thứ tự gây deadlock |
| BE-23 | Service commit đúng một lần, ở cuối. Lỗi giữa chừng thì không có gì được ghi |
| BE-24 | Thao tác thưởng phải chịu được gửi lặp: lần thứ hai bị từ chối, không cộng thêm |
| BE-25 | Không gọi mạng hay LLM khi đang giữ transaction |
| BE-26 | Không truy vấn trong vòng lặp (N+1). Truy vấn danh sách phải có giới hạn |
| BE-27 | Đổi bảng thì tạo migration mới. Không sửa migration đã lên `main` |

## 5. API và bảo mật

| Mã | Quy tắc | Máy |
|---|---|---|
| BE-28 | Không trả model database ra API. Luôn khai báo `response_model` | |
| BE-29 | Đáp án và lời giải thích không có trong `QuestionOut` | pytest |
| BE-30 | Lỗi luật game ném `GameError(code, message)`. Mã lỗi đã phát hành thì không đổi tên | |
| BE-31 | Đổi API thì sinh lại `openapi.json` và `schema.d.ts`, commit cùng nhau | pytest, CI |
| BE-32 | Dữ liệu của người chơi luôn lọc theo `user_id` lấy từ phiên, không nhận từ request | |
| BE-33 | Không ghép chuỗi vào SQL. Không ghi token, mật khẩu ra log | |
| BE-34 | Code do LLM viết chỉ chạy trong sandbox của `generator/`, không bao giờ chạy trên server | |
| BE-35 | Không nuốt lỗi: không `except Exception` rồi bỏ qua | Ruff |

## 6. Test

| Mã | Quy tắc |
|---|---|
| BE-36 | Đổi hành vi thì đổi hoặc thêm test trong cùng lần sửa. Sửa lỗi thì viết test tái hiện lỗi trước |
| BE-37 | Test `core` và `oracle` không cần database. Test service đi qua API với PostgreSQL thật, không mock database |
| BE-38 | Thao tác đổi vàng phải có test gửi hai request cùng lúc |
| BE-39 | Kiểm tra kết quả người chơi thấy, không kiểm tra hàm nội bộ được gọi mấy lần |
| BE-40 | Không xóa, bỏ qua hay nới lỏng test để qua kiểm tra |

## 7. Không lách luật

**BE-41.** Không dùng `# noqa`, `# type: ignore`, hay sửa `ruff.toml`, `.importlinter`, `rules/`, `.claude/` để hết báo lỗi. Nếu quy tắc sai trong một trường hợp cụ thể, dừng lại và hỏi người dùng.

## 8. Xong một chức năng là khi

1. Các lệnh sau đều qua, chạy trong `backend/`:

   ```bash
   uv run ruff check . && uv run ruff format --check .
   uv run mypy && uv run lint-imports && uv run pytest
   ```

2. Đã đọc lại toàn bộ diff và đối chiếu mục 2, 4, 5 của file này.
3. Test mới thất bại khi bỏ phần code vừa viết.
4. Không còn code thừa, `print`, hay TODO không có người nhận.
