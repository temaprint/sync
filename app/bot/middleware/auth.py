from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from app.db.session import async_session_factory
from app.repositories.user import UserRepository


class AuthMiddleware(BaseMiddleware):
    """Load user from database and attach to event data."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user_tg = data.get("event_from_user")
        if user_tg is None:
            return await handler(event, data)

        async with async_session_factory() as session:
            repo = UserRepository(session)
            user = await repo.get_by_telegram_id(user_tg.id)
            if user:
                data["db_user"] = user

        return await handler(event, data)
