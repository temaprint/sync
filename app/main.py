import asyncio
import logging

from fastapi import FastAPI

from app.config import settings

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SyncBot",
    description="Social work sync Telegram bot",
    version="0.1.0",
)

bot_task: asyncio.Task | None = None


@app.on_event("startup")
async def on_startup():
    global bot_task

    from app.db.base import Base
    from app.db.session import engine

    # Import all models so Base.metadata knows about them
    import app.models  # noqa: F401

    # Create tables (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    logger.info("Database tables created")

    # Start bot polling in background
    from app.bot.bot import create_bot, create_dispatcher

    bot = create_bot()
    dp = create_dispatcher()
    bot_task = asyncio.create_task(dp.start_polling(bot))
    logger.info("Bot polling started")


@app.on_event("shutdown")
async def on_shutdown():
    global bot_task
    if bot_task:
        bot_task.cancel()
        try:
            await bot_task
        except asyncio.CancelledError:
            pass
    logger.info("Bot stopped")


@app.get("/health")
@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "syncbot"}


def main():
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )


if __name__ == "__main__":
    main()
