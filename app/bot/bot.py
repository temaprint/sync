import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage

from app.bot.handlers.admin import router as admin_router
from app.bot.handlers.navigation import router as navigation_router
from app.bot.handlers.profile import router as profile_router
from app.bot.handlers.start import router as start_router
from app.bot.handlers.status import router as status_router
from app.bot.handlers.sync import router as sync_router
from app.bot.handlers.team import router as team_router
from app.bot.middleware.auth import AuthMiddleware
from app.config import settings

logger = logging.getLogger(__name__)


def create_bot() -> Bot:
    return Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def create_dispatcher() -> Dispatcher:
    import redis.asyncio as aioredis

    redis = aioredis.from_url(settings.redis_url)
    storage = RedisStorage(redis=redis)
    dp = Dispatcher(storage=storage)

    # Register middleware
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # Register routers
    dp.include_router(navigation_router)
    dp.include_router(start_router)
    dp.include_router(status_router)
    dp.include_router(sync_router)
    dp.include_router(team_router)
    dp.include_router(profile_router)
    dp.include_router(admin_router)

    return dp


async def start_polling() -> None:
    """Start bot in polling mode (for development)."""
    bot = create_bot()
    dp = create_dispatcher()

    logger.info("Starting bot in polling mode...")
    await dp.start_polling(bot)


async def setup_webhook(bot: Bot) -> None:
    """Setup webhook for production mode."""
    dp = create_dispatcher()

    from aiogram.webhook.aiohttp_server import SimpleRequestHandler
    from aiohttp import web

    await bot.set_webhook(
        url=f"{settings.webhook_url}{settings.webhook_path}",
        drop_pending_updates=True,
    )

    app = web.Application()
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path=settings.webhook_path)

    logger.info(f"Webhook set to {settings.webhook_url}{settings.webhook_path}")
    return app
