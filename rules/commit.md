# Quy tắc commit

Áp dụng cho mọi commit trong repo, do người hay AI tạo. Đọc hết file này trước khi commit. Khi review, ghi mã quy tắc (ví dụ `CM-04`).

Chưa có công cụ nào chặn các quy tắc này, người commit phải tự kiểm.

## 1. Chia commit

| Mã | Quy tắc |
|---|---|
| CM-01 | Mỗi commit một chủ đề: một lỗi, một tính năng, một lần refactor, tài liệu hoặc cấu hình |
| CM-02 | Refactor không đi chung với thay đổi hành vi |
| CM-03 | Test đi cùng commit với code mà nó kiểm tra |
| CM-04 | Stage theo đường dẫn cụ thể, không dùng `git add .` hay `git add -A` |
| CM-05 | Một file có hai chủ đề thì tách theo hunk bằng `git add -p` |
| CM-06 | Mỗi commit tự chạy được. Commit nền tảng đứng trước commit dùng đến nó |

Những file sau luôn nằm chung một commit:

- `pyproject.toml` và `uv.lock`; `package.json` và `pnpm-lock.yaml`;
- code đổi API, `openapi.json` và `schema.d.ts` (BE-31);
- code đổi bảng trong `db` và migration của nó (BE-27).

## 2. Viết message

```text
type(scope): mô tả ngắn bằng tiếng Anh
```

| Mã | Quy tắc |
|---|---|
| CM-07 | Dòng đầu theo Conventional Commits, tối đa 72 ký tự, chữ thường, không có dấu chấm cuối |
| CM-08 | Bắt đầu mô tả bằng động từ nguyên thể: `add`, `fix`, `move`. Không dùng `added`, `fixes` |
| CM-09 | Nói rõ đã đổi gì. Không viết chung chung như `update code`, `fix bug`, `wip` |
| CM-10 | Chỉ thêm phần thân khi diff không cho thấy **vì sao**, tối đa hai dòng, cách dòng đầu một dòng trống |

| Type | Dùng khi |
|---|---|
| `feat` | Thêm tính năng |
| `fix` | Sửa lỗi |
| `refactor` | Đổi cấu trúc code, giữ nguyên hành vi |
| `perf` | Tăng tốc, giữ nguyên hành vi |
| `test` | Chỉ thêm hoặc sửa test |
| `docs` | Tài liệu, quy tắc |
| `build` | Thư viện, cấu hình build và lint |
| `ci` | Chỉ sửa `.github/workflows/` |
| `chore` | Việc còn lại |

**Scope** là phần bị ảnh hưởng, chọn tên hẹp nhất: `core`, `services`, `db`, `api`, `backend`, `frontend`, `claude`. Bỏ scope khi thay đổi trải khắp repo.

```text
Đúng:  feat(core): add gold, combo and building rules
Đúng:  refactor(frontend): move from vite to next.js
Sai:   Update code.                         (CM-07, CM-09)
Sai:   feat: added upgrades and fixed login (CM-01, CM-08)
```

## 3. Tác giả

**CM-11.** Tác giả là người dùng, lấy từ `git config user.name` và `user.email`. AI không đổi hai giá trị này và không dùng `--author`.

**CM-12.** Không ghi công cho AI: không có `Co-Authored-By: Claude`, "Generated with Claude Code" hay dòng tương tự trong commit và pull request.

## 4. An toàn

| Mã | Quy tắc |
|---|---|
| CM-13 | Không commit `.env`, mật khẩu, token, dữ liệu trong `backend/data/` hay file model |
| CM-14 | AI chỉ commit khi người dùng yêu cầu |
| CM-15 | AI không tự push, amend, rebase hay force-push. Người dùng yêu cầu việc nào thì chỉ làm việc đó |
| CM-16 | Không dùng `--no-verify` để bỏ qua hook |

## 5. Các bước commit

1. Xem thay đổi: `git status` và `git diff`. Chia file theo chủ đề.
2. Chạy các lệnh ở mục 8 của `rules/backend.md` hoặc `rules/frontend.md` cho phần đã sửa. Còn lỗi thì chưa commit.
3. Với từng nhóm, stage, xem lại phần đã stage rồi mới commit:

   ```bash
   git add backend/src/codekingdom/core/buildings.py backend/tests/core/test_buildings.py
   git diff --staged
   git commit -m "feat(core): add building level cap"
   ```

4. Kiểm tra kết quả bằng `git log --stat` và `git status`.
5. AI báo lại danh sách commit, test nào chưa chạy được và file nào chưa commit.
