from fastapi import FastAPI

from codekingdom.api.errors import register_error_handlers
from codekingdom.api.routes import kingdom, quiz, reviews, session, skills


def create_app() -> FastAPI:
    app = FastAPI(title="CodeKingdom", docs_url="/api/docs", openapi_url="/api/openapi.json")
    register_error_handlers(app)
    for module in (session, kingdom, quiz, skills, reviews):
        app.include_router(module.router, prefix="/api")

    @app.get("/api/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
