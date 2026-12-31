# GAME DESIGN DOCUMENT (GDD)
## Tên dự án: CodeKingdom: Algorithmic Trader
**Phiên bản:** 2.2 (Web, Python, AI)  
**Thể loại:** Giáo dục (Gamification), Quản lý tài nguyên, Chiến thuật  
**Ngôn ngữ phát triển:** Python (backend, AI), TypeScript (frontend)  
**Nền tảng đích:** Web (chạy trên trình duyệt máy tính và điện thoại)  
**Mục tiêu cốt lõi:** Giúp lập trình viên ôn Python và SQL qua việc xây dựng thành trì. Hệ thống ước lượng trình độ của từng người chơi để chọn câu hỏi vừa sức, và tự sinh câu hỏi mới có đáp án được kiểm chứng.

**Điểm khác biệt:**

* Trò chơi không bốc câu hỏi ngẫu nhiên. Nó biết người chơi yếu ở kỹ năng nào và dồn thử thách vào đó.
* Đáp án của câu đoán output lấy từ kết quả chạy thật, không lấy từ lời của LLM.
* Mọi model đều tự chạy, không phụ thuộc API trả phí. Trong game dùng Elo; logistic regression và Deep Knowledge Tracing là thí nghiệm so sánh trên dữ liệu công khai.

---

## 1. Bối Cảnh Game (The Lore)

Vào năm 2048, thế giới bị đe dọa bởi một thế lực hắc ám mang tên **The Great Bug**. Nó đánh sập mạng lưới toàn cầu và biến các dòng code thành quái thú. Thế giới quay về thời trung cổ kỹ thuật số, nơi tri thức lập trình bị phân mảnh và trở thành quyền năng tối cao.

Người chơi hóa thân thành một **Thành Chủ (Lord of Code)**, một trong những lập trình viên cuối cùng còn sống sót, với nhiệm vụ dựng lại **CodeKingdom** từ đống đổ nát.

Đồng hành cùng Thành Chủ là **The Oracle**, một trí tuệ cổ xưa quan sát từng câu trả lời để hiểu người chơi mạnh và yếu ở đâu. Nhưng The Great Bug cũng học được điều đó: những con Boss như `NoneType Phantom`, `RecursionError`, `Deadlock Prime` hay `Overfitting Hydra` luôn đánh vào chỗ yếu nhất của Thành Chủ.

*The Oracle chính là hệ thống AI ở mục 4, được kể bằng ngôn ngữ của game.*

---

## 2. Phạm Vi (Scope)

| Nhóm | Nội dung |
|---|---|
| **Bản đầu (MVP)** | Chơi thử không cần đăng ký, đăng nhập, Học Viện, Kho Báu, Tòa Thị Chính, combo, Sổ Sửa Bug, The Oracle, câu đoán output có kiểm chứng, so sánh model, sinh câu hỏi từ tài liệu |
| **Nếu còn thời gian** | Một con Boss |
| **Làm sau** | Chủ đề Cấu trúc dữ liệu & Giải thuật và Machine Learning, bản đồ giao thương và đoàn buôn, Doanh Trại, nhiệm vụ hằng ngày, danh hiệu, thêm Boss |
| **Không làm** | Ứng dụng Android, chơi nhiều người, chạy code do người chơi gửi lên |

**Khi trễ tiến độ, cắt theo thứ tự:** Boss, sinh câu hỏi từ tài liệu (RAG), Deep Knowledge Tracing.

**Không cắt:** Elo, sandbox kiểm chứng đáp án, bảng đo lường ở mục 4.5.

---

## 3. Hệ Thống Các Chức Năng Chi Tiết (Game Features)

### 3.1. Quản Lý Thành Trì (Base Management)

* **Tòa Thị Chính (Main Core / CPU):** Cấp của Tòa Thị Chính giới hạn cấp tối đa của các công trình khác. Muốn nâng cấp phải trả vàng và trả lời đúng ít nhất **4 trên 5** câu hỏi tổng hợp. Vàng chỉ bị trừ khi vượt qua; trượt thì thử lại ngay với câu khác. Trong lúc thử thách còn dở, người chơi chưa nâng được công trình khác.
* **Học Viện Hoàng Gia (The Academy):** Nơi trả lời câu hỏi, nguồn thu vàng và Điểm Tri Thức chính. Cấp càng cao, vàng sinh ra theo giây càng nhiều.
* **Kho Báu (Memory / RAM):** Giới hạn lượng vàng tối đa. Khi đầy, phần dư bị mất (Memory Leak), nên người chơi có lý do quay lại và nâng cấp.

Bản đầu chỉ dùng hai loại tài nguyên: **Vàng** để nâng cấp và **Điểm Tri Thức** để mở kỹ năng mới. Gỗ, Sắt và Lương thực xuất hiện cùng bản đồ giao thương.

### 3.2. Học Viện & Câu Hỏi (Quiz System)

* **Chủ đề và kỹ năng:** mỗi chủ đề chia thành các kỹ năng nhỏ. The Oracle đo trình độ theo từng kỹ năng.

| Chủ đề | Kỹ năng |
|---|---|
| Python | Kiểu dữ liệu, hàm và phạm vi biến, lớp và đối tượng, iterator và generator |
| SQL | JOIN, GROUP BY, xử lý NULL, window function |

* **Dạng câu hỏi:**
  * Trắc nghiệm 4 lựa chọn về kiến thức.
  * Đoán output của một đoạn code Python hoặc một câu truy vấn SQL, bằng cách chọn đáp án hoặc tự gõ.
* **Chọn câu hỏi:** do The Oracle quyết định (mục 4.2), không bốc ngẫu nhiên.
* **Trả lời đúng:** nhận vàng theo độ khó và Điểm Tri Thức.

| Độ khó | Vàng cơ bản | Combo 3 câu | Combo 5 câu |
|---|---|---|---|
| EASY | 10 | x2 | x3 |
| MEDIUM | 20 | x2 | x3 |
| HARD | 35 | x2 | x3 |

* **Điểm Tri Thức:** EASY 1, MEDIUM 2, HARD 3 điểm, không nhân combo. Ban đầu mở sẵn Kiểu dữ liệu và JOIN; mỗi kỹ năng sau tốn 10 điểm.
* **Bỏ dở câu hỏi:** lần sau vẫn nhận đúng câu đó, để không né được câu khó.
* **Trả lời sai:** không mất tài nguyên và không phải chờ. Combo về 0, game hiện lời giải thích, rồi đưa câu đó vào **Sổ Sửa Bug**.
* **Sổ Sửa Bug:** một câu cùng kỹ năng và gần độ khó sẽ xuất hiện lại sau 1 ngày, 3 ngày, rồi 7 ngày. Trả lời đúng cả ba lần thì bug được "vá" và nhận thêm phần thưởng bằng một câu HARD, không nhân combo. Sai lần nào thì hẹn lại từ đầu.

Phần thưởng tính theo độ khó và trả lời sai làm mất combo, nên cố tình trả lời sai để nhận câu dễ không có lợi về lâu dài.

**Vì sao chọn các mốc này:** The Oracle nhắm tới câu có xác suất đúng khoảng 0,7, nên các mốc thưởng phải tính theo con số đó.

| Mốc | Xác suất đạt khi P = 0,7 |
|---|---|
| Đúng 3 câu liên tiếp | khoảng 34% |
| Đúng 5 câu liên tiếp | khoảng 17% |
| Đúng 10 câu liên tiếp | khoảng 3%, quá hiếm nên không dùng |
| Đúng ít nhất 4 trên 5 câu | khoảng 53% |

### 3.3. Săn Boss "Diệt Bug" (Dungeon Raid)

Tính năng này chỉ làm khi còn thời gian.

* **Lối chơi:** Boss có 100 máu, thành trì có 100 máu. Trả lời đúng gây sát thương theo độ khó: EASY 10, MEDIUM 15, HARD 20.
* **Nhịp tấn công (Tick Rate):** cứ 12 giây Boss ra đòn một lần, mỗi đòn trừ 5 máu, nên một trận dài nhất 4 phút. Trả lời sai không bị phạt thêm, nhưng đã mất thời gian.
* **Cách tính đòn:** server không chạy bộ đếm. Mỗi lần có yêu cầu, server tính lại từ mốc bắt đầu: `so_don = (bay_gio - bat_dau) // 12`. Server khởi động lại cũng không mất trận.
* **Boss thích nghi:** khoảng 60% câu hỏi rơi vào kỹ năng yếu nhất của người chơi theo The Oracle, 40% còn lại chia cho các kỹ năng khác.
* **Không cập nhật trình độ từ trận Boss:** áp lực thời gian đo cả tốc độ đọc, nên kết quả trận chỉ dùng để thưởng. Câu sai cũng không vào Sổ Sửa Bug, combo giữ nguyên.
* **Thắng:** nhận 100 vàng và 5 Điểm Tri Thức. **Thua:** không mất gì, đánh lại được ngay.
* **Rời trận:** Boss vẫn ra đòn. Quay lại khi trận chưa kết thúc thì đánh tiếp đúng câu đang dở.
* **Sau trận:** hiện bảng điểm theo kỹ năng và gợi ý phần nên ôn.

Boss đầu tiên là `NoneType Phantom`. Máu, sát thương, nhịp ra đòn và phần thưởng là giá trị khởi điểm, cần chỉnh lại sau khi chơi thử.

### 3.4. Các Tính Năng Làm Sau

* **Bản đồ giao thương (Graph System):** thành phố là node, đường đi là cạnh có độ dài và độ nguy hiểm. Đoàn buôn mua rẻ bán đắt, tìm đường bằng Dijkstra hoặc A*. Trên đường gặp **Cầu Phao Thuật Toán**, phải giải câu đố mới qua được.
* **Doanh Trại (Worker Pool):** huấn luyện lính hộ tống đoàn buôn.
* **Nhiệm vụ hằng ngày:** hoàn thành 5 câu để nhận rương.
* **Danh hiệu:** *Intern* -> *Junior* -> *Senior* -> *Principal Architect*, dựa trên mức kỹ năng do The Oracle ước lượng thay vì tổng số câu đã làm.
* **Chủ đề mới:** Cấu trúc dữ liệu & Giải thuật, Machine Learning. Cần tìm nguồn tài liệu có giấy phép phù hợp trước khi sinh câu hỏi.

---

## 4. Hệ Thống AI (The Oracle)

### 4.1. Ước Lượng Trình Độ (Knowledge Tracing)

**Bài toán:** dự đoán xác suất người chơi trả lời đúng câu hỏi tiếp theo.

| Cách làm | Mô tả | Dùng ở đâu |
|---|---|---|
| **Elo** | Mỗi người có điểm theo từng kỹ năng, mỗi câu hỏi có điểm độ khó | Chạy trong game từ ngày đầu, và so sánh trên dữ liệu công khai |
| **Logistic regression** | Số lần đúng/sai theo kỹ năng, độ khó, thời gian từ lần ôn trước | So sánh trên dữ liệu công khai |
| **Deep Knowledge Tracing** (LSTM, PyTorch) | Học từ chuỗi câu trả lời | So sánh trên dữ liệu công khai |

Công thức Elo, có tính khả năng đoán mò:

```text
E = 1 / (1 + 10 ^ ((do_kho - trinh_do) / 400))
P = c + (1 - c) * E                          # c: xác suất đoán trúng
trinh_do = trinh_do + K * (ket_qua - P)      # ket_qua: đúng = 1, sai = 0
do_kho   = do_kho   - K * (ket_qua - P)
```

| Giá trị khởi điểm | Mức |
|---|---|
| Xác suất đoán trúng `c` | 0,25 với câu 4 lựa chọn; 0 với câu tự gõ |
| Trình độ người chơi | 1200; kỹ năng chưa có lượt trả lời lấy trung bình các kỹ năng cùng chủ đề |
| Độ khó câu hỏi | EASY 1000, MEDIUM 1200, HARD 1400 |
| `K` | 32 cho người chơi, 16 cho câu hỏi |

**Dữ liệu:** ASSISTments 2009-2010. Cách tải và chạy nằm ở [evaluation.md](evaluation.md).

* Kiểm tra giấy phép sử dụng trước khi dùng.
* Kiểm tra và bỏ bản ghi trùng. Một lượt trả lời gắn nhiều kỹ năng có thể bị lặp thành nhiều dòng, làm AUC cao giả.
* Đây là dữ liệu môn học khác, nên model huấn luyện trên đó **chỉ dùng để so sánh phương pháp**, không đưa thẳng vào game.

**Cách đánh giá:**

* Chia tập train/test **theo người học**, để một người không xuất hiện ở cả hai tập.
* Mọi model chỉ được dùng các lượt trả lời trước thời điểm dự đoán. Elo dự đoán xong mới cập nhật điểm.
* Đo AUC và log loss, so với mốc đơn giản là tỷ lệ đúng trung bình của từng câu hỏi.
* Deep Knowledge Tracing có thể không thắng logistic regression. Khi đó vẫn báo cáo đúng số đo và giải thích lý do.

**Khi nào thay Elo trong game:** khi đã có đủ lượt trả lời thật, huấn luyện lại logistic regression bằng dữ liệu của game. Chỉ thay nếu nó dự đoán tốt hơn Elo trên các lượt được chọn ngẫu nhiên (mục 4.2).

### 4.2. Chọn Câu Hỏi

1. Ưu tiên câu đến hạn trong Sổ Sửa Bug.
2. Nếu không có, chọn kỹ năng trong số đã mở: 50% số lần lấy kỹ năng yếu nhất, 50% chia đều cho các kỹ năng còn lại.
3. Trong kỹ năng đó, lấy các câu người chơi chưa gặp trong 7 ngày gần đây. Khi hết câu thì rút ngắn khoảng này lại.
4. Tính P cho từng câu, chọn câu có P gần **0,7** nhất: đủ khó để học, đủ dễ để không nản.
5. Không đưa hai biến thể của cùng một mẫu câu trong cùng một ngày.

Khoảng 10% số lần, bỏ qua bước 2 và 4 để chọn ngẫu nhiên trong các câu hợp lệ. Các lượt này được đánh dấu trong bảng `attempts`, nên có thể đánh giá model trên dữ liệu không bị lệch theo chính model đó.

### 4.3. Câu Đoán Output Có Kiểm Chứng

LLM chỉ viết đoạn code hoặc câu truy vấn. **Đáp án lấy từ kết quả chạy thật**, không lấy từ lời LLM. Toàn bộ chạy ngoại tuyến, không bao giờ chạy trên server game.

**Quy trình:**

1. LLM mã nguồn mở viết một **mẫu câu có tham số**. Mỗi mẫu tạo ra nhiều biến thể bằng cách đổi giá trị đầu vào.
2. Chạy từng biến thể trong sandbox để lấy đáp án.
3. Cho LLM đoán output mười lần, mỗi lần nháp một hai câu ngắn. Các lần đoán sai trở thành lựa chọn nhiễu.
4. Nếu không đủ 3 lựa chọn nhiễu khác nhau thì chuyển thành câu tự gõ.
5. Tỷ lệ LLM đoán sai dùng để gợi ý độ khó ban đầu. Elo sẽ chỉnh lại theo người chơi thật.
6. Người duyệt xem từng mẫu câu qua pull request trước khi đưa vào game.

**Công cụ:** `qwen3.5:9b` (giấy phép Apache 2.0) chạy bằng Ollama ngay trên máy người soạn, vừa card đồ họa 12 GB.

**Kinh nghiệm khi thử:**

* Cả 18 bản nháp LLM viết đều chạy được, nhưng không bản nào dùng nguyên được. Biến thể thường chỉ đổi con số, và 4 bản không hề chạm tới chỗ dễ nhầm cần kiểm tra. Người soạn giữ ý tưởng rồi viết lại; 14 mẫu SQL cuối viết tay từ đầu.
* Bắt LLM trả lời ngay thì nó đoán bừa: đúng 5/24 lần, so với 15/24 khi được nháp ngắn. Có nháp thì các lần sai cũng giống lỗi của người học hơn.
* Người soạn đọc hết lựa chọn nhiễu và bỏ cái vô lý. Câu có đáp án dài hoặc nhiều dòng mà thiếu lựa chọn thì lấy thêm đáp án của biến thể cùng mẫu, vì gõ tay đáp án dài trên điện thoại rất khó.

**Sandbox:**

| Loại | Cách chạy |
|---|---|
| Chung | Container Docker riêng, không mạng, không quyền root, giới hạn RAM, CPU và số tiến trình |
| Python | Ổ đĩa chỉ đọc, dừng sau 2 giây. Chạy hai lần với `PYTHONHASHSEED` khác nhau, kết quả khác nhau thì loại |
| SQL | PostgreSQL tạm với dữ liệu mẫu, `statement_timeout` 2 giây, xóa sau khi chạy. Truy vấn trả nhiều dòng phải có `ORDER BY` cho thứ tự duy nhất |

### 4.4. Sinh Câu Hỏi Kiến Thức Từ Tài Liệu (RAG + LLM)

Chạy ngoại tuyến theo lô trên máy cá nhân hoặc Google Colab. Server game chỉ đọc câu hỏi đã duyệt, nên không cần GPU.

1. Cắt tài liệu chính thức (Python, PostgreSQL) thành đoạn theo từng mục và tạo embedding bằng `qwen3-embedding:0.6b`.
2. Tìm các đoạn liên quan đến kỹ năng cần thêm câu hỏi.
3. LLM mã nguồn mở viết câu hỏi dạng JSON, kiểm tra khuôn dạng bằng Pydantic.
4. Lọc tự động: đủ 4 lựa chọn khác nhau, câu trích dẫn có thật trong tài liệu, không trùng câu cũ (so embedding).
5. Cho LLM đọc lại đoạn tài liệu và trả lời ba lần mà không thấy đáp án. Có lần nào khác đáp án đã ghi thì loại.
6. Xuất ra file TOML, kèm câu trích dẫn và link tới mục nguồn. Người duyệt xem qua pull request và xác nhận chỉ có một đáp án đúng. Chỉ câu đã merge mới được nạp vào game.

**Kết quả lần đầu:** từ 48 chủ đề, LLM viết 129 câu, 99 câu qua bộ lọc, duyệt sơ bộ giữ 43 câu. Lý do bỏ nhiều nhất là sai kiến thức và câu chữ khó hiểu (mỗi loại 15 câu), rồi tới có hơn một đáp án đúng (10 câu). Bước cho LLM tự trả lời lại gần như không bắt được lỗi nào trong số này, nên không thể thay người duyệt.

### 4.5. Chỉ Số Đo Lường

| Phần | Chỉ số | Kết quả |
|---|---|---|
| Tỷ lệ đúng trung bình (mốc so sánh) | AUC / log loss | *điền sau* |
| Elo | AUC / log loss | *điền sau* |
| Logistic regression | AUC / log loss | *điền sau* |
| Deep Knowledge Tracing | AUC / log loss | *điền sau* |
| Câu đoán output | % LLM tự đoán đúng output, so với kết quả chạy thật | 52,9% (Python 69,7%, SQL 34,6%) |
| Sinh câu hỏi từ tài liệu | % dùng được, duyệt tay 100 câu | 43% (43/99, Claude duyệt sơ bộ, chờ người duyệt xác nhận) |

Bốn dòng đầu đo trên cùng một tập test của dữ liệu công khai.

Dòng câu đoán output đo `qwen3.5:9b` trên 207 biến thể của 40 mẫu câu, mỗi câu đoán 10 lần và chỉ nháp ngắn. Khác nhau ở dấu cách, dấu nháy hay dấu phẩy vẫn tính là đúng. Số này cho thấy vì sao đáp án phải lấy từ kết quả chạy thật.

---

## 5. Kiến Trúc Kỹ Thuật

### 5.1. Công Nghệ

| Phần | Công nghệ |
|---|---|
| Backend | FastAPI, SQLAlchemy, Alembic, Pydantic |
| Cơ sở dữ liệu | PostgreSQL |
| Frontend | Next.js (xuất file tĩnh), TypeScript, TanStack Query |
| Nối frontend với backend | JSON API, type của frontend sinh từ OpenAPI, dữ liệu giả bằng MSW |
| Hình ảnh | Bộ hình pixel Tiny Town và Tiny Dungeon của Kenney (CC0), ghép cảnh từ ô 16 × 16, chuyển động bằng CSS |
| Trận Boss | Frontend hỏi lại trạng thái mỗi 2 giây, không cần WebSocket |
| Tìm kiếm embedding | NumPy, chạy ngoại tuyến. Vài nghìn đoạn tài liệu nên chưa cần pgvector |
| AI | NumPy (logistic regression), PyTorch (Deep Knowledge Tracing), Ollama (LLM và embedding chạy trên máy) |
| Kiểm thử, đóng gói | pytest, Ruff, import-linter, Vitest, Docker Compose, GitHub Actions |

### 5.2. Cấu Trúc Thư Mục

Một repo chứa hai project. Frontend và backend chạy chung một domain.

```text
codekingdom/
├── backend/                 # một project Python
│   ├── src/codekingdom/     # phần được deploy
│   │   ├── api/             # route, khuôn dạng JSON
│   │   ├── services/        # thao tác của người chơi, giữ transaction; chia theo module
│   │   ├── core/            # luật game thuần Python; chia theo module
│   │   ├── oracle/          # Elo, chọn câu hỏi
│   │   └── db/              # bảng dữ liệu, kết nối
│   ├── migrations/
│   ├── content/questions/   # câu đã duyệt, dạng JSONL (tuần 2)
│   ├── generator/           # mẫu câu, sandbox (tuần 4), RAG (tuần 7)
│   ├── training/            # huấn luyện, đánh giá (tuần 5)
│   ├── openapi.json         # hợp đồng API, sinh từ code
│   └── tests/
├── frontend/                # Next.js
│   └── src/
│       ├── app/             # mỗi màn hình một trang, ghép các tính năng
│       ├── api/             # type sinh từ openapi.json
│       ├── features/        # mỗi tính năng một thư mục
│       ├── components/      # vẽ cảnh, nhân vật, hộp thoại dùng chung
│       └── mocks/           # API giả để làm giao diện trước
├── docs/
├── compose.yml
└── .github/workflows/
```

* Lớp trên chỉ gọi xuống lớp dưới: `api` -> `services` -> `db` -> `core`. CI kiểm tra bằng import-linter.
* `core/` và `oracle/` không import FastAPI hay SQLAlchemy, nên test rất nhanh. `training/` dùng chung đúng file Elo với game.
* Next.js chỉ làm giao diện, không viết Route Handler hay Server Action. Luật game chỉ nằm ở backend.
* Server không cài NumPy hay PyTorch, và không gọi LLM.
* Frontend không tự tính thưởng. Vàng và combo luôn lấy từ server.

### 5.3. Bảng Dữ Liệu Chính

| Bảng | Nội dung |
|---|---|
| `users` | Tài khoản, gồm cả người chơi thử. Khi đăng ký thì giữ nguyên tiến độ |
| `login_sessions` | Phiên đăng nhập, gồm cả người chơi thử |
| `kingdoms` | Vàng, Điểm Tri Thức, cấp công trình, combo, thời điểm cập nhật cuối |
| `questions` | Nội dung, dạng câu, lựa chọn, đáp án, giải thích, kỹ năng, điểm độ khó, mẫu câu gốc, còn dùng hay đã gỡ, nguồn |
| `attempts` | Ai trả lời câu nào, đúng/sai, mất bao lâu, và các cột phục vụ đánh giá bên dưới |
| `challenges` | Mỗi lần thử nâng Tòa Thị Chính và kết quả |
| `skills` | Kỹ năng đã mở, trình độ của từng người theo từng kỹ năng |
| `question_reports` | Câu hỏi bị người chơi báo lỗi, kèm lý do |
| `reviews` | Sổ Sửa Bug: câu cần ôn và ngày đến hạn |
| `battles` | Trận Boss: thời điểm bắt đầu, máu và kết quả |

Các cột phục vụ đánh giá trong `attempts`:

| Cột | Ý nghĩa |
|---|---|
| `predicted_p` | P dự đoán lúc đưa câu hỏi |
| `model_version` | Phiên bản model đã dự đoán |
| `is_random` | Câu này có phải được chọn ngẫu nhiên không |
| `context` | Học, ôn lại, nâng cấp hay Boss |

Phải ghi các cột này từ lượt trả lời đầu tiên, vì về sau không khôi phục được.

### 5.4. API Chính

Mọi đường dẫn có tiền tố `/api`, nhận và trả JSON.

| Phương thức | Đường dẫn | Việc |
|---|---|---|
| GET | `/health` | Server còn chạy không |
| GET | `/session` | Tên người chơi, rỗng nếu đang chơi thử |
| POST | `/session/guest` | Bắt đầu chơi thử |
| POST | `/session/register` | Tạo tài khoản, giữ nguyên tiến độ chơi thử |
| POST | `/session/login` | Đăng nhập. Sai 5 lần thì khóa 15 phút |
| POST | `/session/logout` | Đăng xuất |
| GET | `/kingdom` | Xem thành trì, tính vàng đã sinh ra |
| POST | `/buildings/{name}/upgrade` | Nâng cấp công trình |
| POST | `/challenges` | Mở thử thách nâng Tòa Thị Chính, hoặc lấy câu tiếp theo |
| POST | `/questions/next` | The Oracle chọn câu tiếp theo |
| POST | `/attempts/{id}/answer` | Trả lời, nhận thưởng |
| POST | `/attempts/{id}/report` | Báo lỗi câu hỏi |
| GET | `/skills` | Bản đồ kỹ năng của người chơi |
| POST | `/skills/{name}/unlock` | Mở kỹ năng bằng Điểm Tri Thức |
| GET | `/reviews` | Sổ Sửa Bug: câu chưa vá và ngày đến hạn |
| POST | `/battles` | Bắt đầu trận Boss, hoặc quay lại trận đang dở |
| GET | `/battles/{id}` | Trạng thái trận Boss, tính lại số đòn đã ra |
| POST | `/battles/{id}/questions/next` | Câu tiếp theo trong trận |

### 5.5. Quy Tắc Chống Lỗi Và Gian Lận

* Đáp án đúng không bao giờ gửi xuống trình duyệt trước khi người chơi trả lời.
* Mỗi lượt hỏi chỉ trả lời được một lần. Gửi lặp lại không được cộng vàng thêm.
* Thời gian tính theo đồng hồ server.
* Mọi thao tác đổi vàng nằm trong transaction có khóa dòng (`SELECT ... FOR UPDATE`).

---

## 6. Cấu Trúc Dữ Liệu & Giải Thuật Áp Dụng (Dưới Góc Nhìn Python)

1. **`dict` & `Enum`:** quản lý câu hỏi theo kỹ năng, trạng thái công trình và hiệu ứng.
2. **`heapq` (Priority Queue):** chọn câu có P gần 0,7 nhất; sau này xếp lịch cho nhiều đoàn buôn.
3. **`collections.deque`:** lưu các câu vừa gặp để không hỏi lặp.
4. **Tính toán lười (lazy evaluation):** không chạy bộ đếm mỗi giây cho từng người. Chỉ lưu mốc thời gian và tính khi cần, dùng cho cả vàng và đòn đánh của Boss: `vang = min(suc_chua, vang_cu + toc_do * so_giay)`.
5. **Tìm kiếm vector:** tìm tài liệu liên quan và phát hiện câu hỏi trùng.
6. **Graph, Dijkstra, A\*:** dùng khi làm bản đồ giao thương.

---

## 7. Lộ Trình Phát Triển (khoảng 2 giờ/ngày, 8 tuần)

| Tuần | Việc | Xong khi |
|---|---|---|
| 1 | Luật game trong `core/`, database, đăng nhập và chơi thử; chốt hợp đồng API, giao diện chạy bằng API giả | Test luật game chạy xanh, chơi thử được trên API giả |
| 2 | Giao diện Học Viện, thành trì, 50 câu soạn tay, Docker, deploy | Người lạ mở link là chơi được trọn vòng: trả lời, nhận vàng, nâng cấp |
| 3 | Elo, chọn câu hỏi, Sổ Sửa Bug, trang kỹ năng | Hai người chơi khác trình độ nhận câu hỏi khác nhau |
| 4 | Sandbox, câu đoán output cho Python và SQL | Có 40 mẫu câu đã duyệt, mỗi mẫu khoảng 5 biến thể |
| 5 | Chuẩn bị dữ liệu công khai, mốc so sánh, Elo, logistic regression | Điền xong 3 dòng đầu bảng 4.5 |
| 6 | Deep Knowledge Tracing | Điền xong dòng thứ 4 bảng 4.5 |
| 7 | RAG và sinh câu hỏi từ tài liệu | Duyệt tay xong 100 câu, điền xong bảng 4.5 |
| 8 | Chơi thử, sửa lỗi, README, video demo; Boss nếu còn thời gian | README có số đo thật và link chơi |

---

## 8. Rủi Ro

| Rủi ro | Cách xử lý |
|---|---|
| Ít người chơi, thiếu dữ liệu | Deploy từ tuần 2, chơi không cần đăng ký, dùng Elo trong game, đánh giá model trên dữ liệu công khai |
| Người chơi thấy hết câu hỏi vừa sức | Dùng mẫu câu có tham số để tạo nhiều biến thể; theo dõi số câu còn lại theo kỹ năng và độ khó |
| Câu hỏi AI sinh ra sai kiến thức | Đáp án câu đoán output lấy từ chạy thật; câu kiến thức luôn kèm nguồn và duyệt tay; có nút báo lỗi câu hỏi |
| Code sinh ra gây hại | Chỉ chạy ngoại tuyến trong container cô lập |
| Làm game quá nhiều, AI quá ít | Theo đúng phạm vi và thứ tự cắt ở mục 2 |
| Không có GPU | Dùng model nhỏ hoặc Google Colab |
