from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        return await self.get_by_field("telegram_id", telegram_id)

    async def get_or_create(
        self,
        telegram_id: int,
        username: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
    ) -> User:
        user = await self.get_by_telegram_id(telegram_id)
        if user is None:
            user = await self.create(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name,
            )
        else:
            changed = False
            if username and user.username != username:
                user.username = username
                changed = True
            if first_name and user.first_name != first_name:
                user.first_name = first_name
                changed = True
            if last_name and user.last_name != last_name:
                user.last_name = last_name
                changed = True
            if changed:
                await self.session.flush()
        return user

    async def get_users_with_active_status(self, status: str | None = None) -> list[User]:
        """Get all users who have an active (non-expired) status."""
        from datetime import datetime, timezone

        from app.models.status import UserStatus

        now = datetime.now(timezone.utc)
        # Subquery: latest status per user
        subq = (
            select(UserStatus.user_id, UserStatus.status)
            .where((UserStatus.expires_at.is_(None)) | (UserStatus.expires_at > now))
            .distinct(UserStatus.user_id)
            .order_by(UserStatus.user_id, UserStatus.set_at.desc())
            .subquery()
        )
        stmt = select(User).join(subq, User.id == subq.c.user_id)
        if status:
            stmt = stmt.where(subq.c.status == status)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
