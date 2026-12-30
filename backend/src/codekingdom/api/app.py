from fastapi import FastAPI

from codekingdom.api.constants import API_PREFIX
from codekingdom.api.errors import register_error_handlers
from codekingdom.api.routes import accounts, battle, kingdom, quiz, reviews, skills


def create_app() -> FastAPI:
    app = FastAPI(
        title="CodeKingdom", docs_url=f"{API_PREFIX}/docs", openapi_url=f"{API_PREFIX}/openapi.json"
    )
    register_error_handlers(app)
    for module in (accounts, kingdom, quiz, skills, reviews, battle):
        app.include_router(module.router, prefix=API_PREFIX)

    @app.get(f"{API_PREFIX}/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
