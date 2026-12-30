# Đưa game lên mạng

Một máy chủ nhỏ (1 GB RAM là đủ) chạy cả game: Caddy phục vụ giao diện và chuyển `/api` vào backend, nên mọi thứ
chung một domain. Database không mở cổng ra ngoài.

## Chuẩn bị

1. Thuê máy chủ Linux, cài Docker và Git.
2. Trỏ tên miền về địa chỉ IP của máy chủ. Mở cổng 80 và 443.
3. Trên máy chủ:

   ```bash
   git clone <địa chỉ repo> codekingdom && cd codekingdom
   cp .env.prod.example .env.prod    # rồi điền tên miền và mật khẩu database
   docker compose --env-file .env.prod -f compose.prod.yml up -d --build
   ```

Lệnh cuối tự tạo bảng, nạp câu hỏi, xin chứng chỉ HTTPS và bật game. Kiểm tra bằng `https://<tên miền>/api/health`.

Muốn thử trên máy mình, đặt `SITE_ADDRESS=http://localhost` và `COOKIE_SECURE=false`.

## Cập nhật bản mới

```bash
git pull && docker compose --env-file .env.prod -f compose.prod.yml up -d --build
```

Migration và câu hỏi mới được chạy trước khi backend khởi động lại. Nếu bước đó lỗi, xem bằng
`docker compose --env-file .env.prod -f compose.prod.yml logs prepare`.

## Sao lưu và khôi phục

Mỗi ngày có một bản trong thư mục `backups/`, giữ 14 bản gần nhất. Hãy chép chúng sang máy khác, vì máy chủ hỏng thì
bản sao lưu trên đó cũng mất.

Khôi phục thử vào database riêng, không đụng dữ liệu đang chạy:

```bash
alias prod='docker compose --env-file .env.prod -f compose.prod.yml'
prod exec -T postgres createdb -U codekingdom restore_trial
prod exec -T postgres pg_restore -U codekingdom -d restore_trial --exit-on-error < backups/<tên file>.dump
prod exec -T postgres psql -U codekingdom -d restore_trial -c "SELECT count(*) FROM users"
prod exec -T postgres dropdb -U codekingdom restore_trial
```

Khôi phục thật, **ghi đè dữ liệu đang chạy**:

```bash
prod stop backend
prod exec -T postgres pg_restore -U codekingdom -d codekingdom --clean --if-exists --exit-on-error < backups/<tên file>.dump
prod start backend
```
