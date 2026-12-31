# Quy tắc code frontend

Áp dụng cho mọi file trong `frontend/`. Đọc hết file này trước khi sửa code. Khi review, ghi mã quy tắc (ví dụ `FE-12`).

Cột **Máy** cho biết quy tắc được công cụ nào chặn. Quy tắc không có công cụ chặn vẫn bắt buộc, người viết phải tự kiểm.

## 1. Kiến trúc và mẫu thiết kế

Chia theo tính năng. Next.js chỉ làm giao diện và được xuất thành file tĩnh.

```text
app  ->  features/<tên>  ->  components, api
```

| Thư mục | Nội dung |
|---|---|
| `src/app` | Trang, layout, provider, và chỗ ghép các feature lại với nhau |
| `src/features/<tên>` | Một màn hình hoặc tính năng: component, hook, hàm hiển thị, test. Thư mục phẳng |
| `src/components` | Component dùng chung, không biết gì về game. Tạo khi có từ hai feature cần |
| `src/api` | Client, type sinh tự động, khóa cache |
| `src/mocks` | API giả cho `pnpm dev:mock` |

| Mã | Quy tắc | Máy |
|---|---|---|
| FE-01 | Lần đầu dùng một API của Next.js thì đọc trang tương ứng trong `node_modules/next/dist/docs/`, vì bản đang cài có thể khác trí nhớ | |
| FE-02 | Không viết Route Handler, Server Action, hay đọc cookie phía server. Luật game chỉ nằm ở backend | ESLint |
| FE-03 | Feature không import feature khác, `app` hay `mocks`. `api` và `components` không import lên trên | ESLint |
| FE-04 | Không dùng đường dẫn động như `/battles/[id]`, vì ID không có lúc build. Dùng `/battle?id=...` | build |

**Mẫu thiết kế dùng trong dự án.** Gặp vấn đề ở cột trái thì dùng đúng mẫu ở cột phải:

| Vấn đề | Mẫu | Ví dụ |
|---|---|---|
| Vừa lấy dữ liệu vừa hiển thị | **Tách điều phối và hiển thị**: panel gọi hook, component con chỉ nhận props | `AcademyPanel` và `QuestionCard` |
| Gọi API, quản lý trạng thái server | **Custom hook** bọc TanStack Query | `useKingdom` |
| Chi tiết HTTP, dạng lỗi | **Adapter** | `api/client.ts` |
| Chọn chữ hoặc component theo loại | **Bảng tra** `Record<Kiểu, ...>` | `BUILDING_NAMES` |
| Component có nhiều biến thể | **Ghép bằng `children`**, không thêm cờ bool | `Providers` |
| Nhiều trạng thái loại trừ nhau | **Discriminated union** | `{ status: "won"; gold: number } \| { status: "lost" }` |

**Không dùng:** Redux hay store toàn cục khi chưa có trạng thái client dùng chung, component dạng class, HOC tự viết, file `index.ts` chỉ để export lại.

## 2. SOLID, áp dụng cụ thể

| Mã | Nguyên tắc | Bắt buộc | Dấu hiệu vi phạm |
|---|---|---|---|
| FE-05 | **S**: một lý do để thay đổi | Component hoặc điều phối, hoặc hiển thị. Phép tính nằm trong hàm thuần riêng | Component vừa gọi API, vừa tính vàng, vừa vẽ danh sách |
| FE-06 | **O**: mở để thêm, đóng để sửa | Thêm loại mới bằng cách thêm vào bảng tra hoặc truyền `children` | Component có props `isBoss`, `isQuiz`, `isSmall` |
| FE-07 | **L**: bản thay thế giữ đúng cam kết | Component bọc `<button>` nhận và chuyển tiếp mọi props của `<button>` | Nút tự viết làm mất `disabled` hay `type` |
| FE-08 | **I**: giao diện nhỏ | Component chỉ nhận props nó dùng | Truyền cả `kingdom` khi chỉ cần `gold` |
| FE-09 | **D**: phụ thuộc vào thứ trừu tượng | Component phụ thuộc hook và props. Không biết đường dẫn API hay khóa cache | Component import `api` trực tiếp |

**Không trừu tượng hóa sớm:** chỉ tách component dùng chung khi có nơi thứ hai cần thật. Chỉ gộp code lặp khi nó lặp lần thứ ba và đổi vì cùng một lý do.

## 3. Dữ liệu và trạng thái

| Mã | Quy tắc | Máy |
|---|---|---|
| FE-10 | Gọi API qua `src/api/client.ts`, không gọi `fetch` trực tiếp | ESLint |
| FE-11 | Không lưu trạng thái game hay phiên đăng nhập trong `localStorage`, `sessionStorage` | ESLint |
| FE-12 | Vàng, combo, thưởng lấy từ server. Phép tính ở client chỉ để hiển thị | |
| FE-13 | Dữ liệu server chỉ nằm trong TanStack Query, không chép sang `useState` | |
| FE-14 | Khóa cache khai báo ở `api/queryKeys.ts`. Đổi dữ liệu xong thì `invalidateQueries` | |
| FE-15 | Type của API lấy từ `schema.d.ts`. Không viết tay, không sửa file sinh tự động | CI |
| FE-16 | Giá trị tính được từ props hay state thì tính khi render, không lưu thành state | |
| FE-17 | `useEffect` chỉ để nối với thứ ngoài React như timer, sự kiện trình duyệt. Luôn dọn dẹp. Không dùng để lấy dữ liệu | ESLint một phần |

## 4. Viết component

| Mã | Quy tắc | Máy |
|---|---|---|
| FE-18 | Không dùng `any`, `!`, `@ts-ignore`. Chỉ ép kiểu bằng `as` ở `src/api` và `src/mocks` | ESLint một phần |
| FE-19 | File tối đa 200 dòng, hàm tối đa 80 dòng, độ phức tạp tối đa 10, tối đa 3 tham số | ESLint |
| FE-20 | `"use client"` đặt ở nơi cao nhất cần nó, không lặp lại ở mọi file con | |
| FE-21 | Props không bắt buộc phải có lý do. Cờ bool đặt tên `is...`, `has...`, `can...` hoặc theo thuộc tính HTML | |
| FE-22 | `key` là ID của dữ liệu, không dùng số thứ tự nếu danh sách đổi được | |
| FE-23 | Chữ hiển thị bằng tiếng Việt có dấu, tên trong code bằng tiếng Anh | |
| FE-24 | Chú thích giải thích **vì sao**. Không diễn lại code, không để code đã tắt | |
| FE-36 | Câu chữ, giới hạn và con số có ý nghĩa nằm trong `constants.ts` của từng thư mục (`TEXT`, `MESSAGES`, `LIMITS`). Không viết thẳng vào component hay hàm | |

## 5. Giao diện

| Mã | Quy tắc |
|---|---|
| FE-25 | Mỗi lần lấy dữ liệu phải xử lý đủ: đang tải, lỗi, rỗng, có dữ liệu |
| FE-26 | Nút gửi bị khóa khi đang gửi. Lỗi hiện trong `role="alert"`, kết quả trong `role="status"` |
| FE-27 | Dùng thẻ HTML đúng nghĩa: `button`, `label`, `form`. Dùng được hoàn toàn bằng bàn phím |
| FE-28 | Chạy tốt từ màn hình rộng 360px. Đoạn code dài thì cuộn trong khung, không đẩy cả trang |
| FE-29 | Màu lấy từ biến trong `globals.css`. Không báo đúng/sai chỉ bằng màu |
| FE-30 | Hiệu ứng tắt được theo `prefers-reduced-motion` |
| FE-31 | Không dùng `dangerouslySetInnerHTML` (ESLint chặn). Câu hỏi và code luôn hiển thị dạng chữ |

## 6. Test

| Mã | Quy tắc |
|---|---|
| FE-32 | Hàm thuần trong feature phải có test đặt cạnh file đó |
| FE-33 | Sửa lỗi thì viết test tái hiện lỗi trước. Không xóa hay bỏ qua test để qua kiểm tra |
| FE-34 | Thêm hoặc đổi API thì cập nhật `src/mocks` để `pnpm dev:mock` vẫn chạy |

## 7. Không lách luật

**FE-35.** Không dùng `eslint-disable`, hay sửa `eslint.config.mjs`, `tsconfig.json`, `rules/`, `.claude/` để hết báo lỗi. Nếu quy tắc sai trong một trường hợp cụ thể, dừng lại và hỏi người dùng.

## 8. Xong một chức năng là khi

1. Các lệnh sau đều qua, chạy trong `frontend/`:

   ```bash
   pnpm lint && pnpm typecheck && pnpm test && pnpm build
   ```

2. Đã đọc lại toàn bộ diff và đối chiếu mục 2, 3, 5 của file này.
3. Không còn code thừa, `console.log`, hay TODO không có người nhận.
4. Nói rõ phần nào chưa được xem trên trình duyệt thật.
