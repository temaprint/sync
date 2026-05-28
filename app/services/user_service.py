from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import (
    ActiveDaysEnum,
    ActiveTimeEnum,
    FocusAreaEnum,
    UserStatusEnum,
    WorkStyleEnum,
)
from app.models.user import User
from app.repositories.profile import ProfileRepository
from app.repositories.status import StatusRepository
from app.repositories.user import UserRepository


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.profile_repo = ProfileRepository(session)
        self.status_repo = StatusRepository(session)

    async def get_or_create_user(
        self,
        telegram_id: int,
        username: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
    ) -> User:
        user = await self.user_repo.get_or_create(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )
        await self.session.commit()
        return user

    async def get_user(self, telegram_id: int) -> User | None:
        return await self.user_repo.get_by_telegram_id(telegram_id)

    async def update_timezone(self, user_id: int, timezone: str) -> User:
        user = await self.user_repo.get(user_id)
        if user:
            user = await self.user_repo.update(user, timezone=timezone)
            await self.session.commit()
        return user

    async def update_profile(
        self,
        user_id: int,
        active_time: ActiveTimeEnum | None = None,
        active_days: ActiveDaysEnum | None = None,
        focus_area: FocusAreaEnum | None = None,
        work_style: WorkStyleEnum | None = None,
        onboarding_completed: bool | None = None,
        bio: str | None = None,
    ):
        kwargs = {}
        if active_time is not None:
            kwargs["active_time"] = active_time
        if active_days is not None:
            kwargs["active_days"] = active_days
        if focus_area is not None:
            kwargs["focus_area"] = focus_area
        if work_style is not None:
            kwargs["work_style"] = work_style
        if onboarding_completed is not None:
            kwargs["onboarding_completed"] = onboarding_completed
        if bio is not None:
            kwargs["bio"] = bio

        profile = await self.profile_repo.create_or_update(user_id, **kwargs)
        await self.session.commit()
        return profile

    async def set_status(
        self, user_id: int, status: UserStatusEnum, note: str | None = None
    ):
        status_record = await self.status_repo.set_status(user_id, status, note)
        await self.session.commit()
        return status_record

    async def get_current_status(self, user_id: int):
        return await self.status_repo.get_current_status(user_id)

    async def get_status_counts(self) -> dict[str, int]:
        return await self.status_repo.count_active()

    async def get_online_users(self, status: str | None = None) -> list[User]:
        return await self.user_repo.get_users_with_active_status(status)
