FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
WORKDIR /app
# Cài thư viện trước, để sửa code không phải cài lại từ đầu.
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY backend/ ./
RUN uv sync --locked --no-dev --no-editable

FROM python:3.13-slim
RUN useradd --no-create-home game
WORKDIR /app
COPY --from=build /app/.venv .venv
COPY backend/alembic.ini ./
COPY backend/migrations migrations
COPY backend/content content
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER game
EXPOSE 8000
# Caddy giữ kết nối rảnh 120 giây. API đóng trước thì Caddy có lúc gửi vào kết nối vừa đóng và trả lỗi.
CMD ["uvicorn", "codekingdom.api.app:app", "--host", "0.0.0.0", "--port", "8000", \
     "--timeout-keep-alive", "130"]
