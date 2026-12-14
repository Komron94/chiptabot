from contextlib import asynccontextmanager

from aiogram import Bot
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from chiptabot.api import buyer, staff, webhooks
from chiptabot.bot.main import build_dispatcher
from chiptabot.config import Settings
from chiptabot.database import create_database
from chiptabot.service import ServiceError, TicketService


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings if settings is not None else Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine, sessions = create_database(settings.database_url)
        service = TicketService(sessions, settings)
        app.state.service = service
        app.state.bot = None
        try:
            if settings.bot_token and settings.telegram_webhook_secret:
                app.state.bot = Bot(settings.bot_token.get_secret_value())
                app.state.dispatcher = build_dispatcher(service)
            yield
        finally:
            if app.state.bot:
                await app.state.bot.session.close()
            await engine.dispose()

    app = FastAPI(title="ChiptaBot", version="0.1.0", lifespan=lifespan)
    app.include_router(buyer.router)
    app.include_router(staff.router)
    app.include_router(webhooks.router)

    @app.exception_handler(ServiceError)
    async def domain_error(request: Request, error: ServiceError):
        status = {"NOT_FOUND": 404, "PAYMENT_DISABLED": 503, "PAYMENT_MISMATCH": 422}.get(error.code, 409)
        return JSONResponse({"code": error.code}, status_code=status)

    @app.middleware("http")
    async def disable_private_caching(request: Request, call_next):
        response = await call_next(request)
        if request.url.path.startswith(("/v1/session", "/v1/orders", "/v1/me", "/v1/gate")):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/health")
    async def health(request: Request):
        try:
            async with request.app.state.service.sessions() as db:
                await db.execute(text("SELECT 1"))
        except (SQLAlchemyError, OSError, TimeoutError):
            return JSONResponse({"status": "database_unavailable"}, status_code=503)
        return {"status": "ok"}

    return app
