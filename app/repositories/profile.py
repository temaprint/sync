from sqlalchemy.ext.asyncio import AsyncSession

from app.models.profile import UserProfile
from app.repositories.base import BaseRepository


class ProfileRepository(BaseRepository[UserProfile]):
    def __init__(self, session: AsyncSession):
        super().__init__(UserProfile, session)

    async def get_by_user_id(self, user_id: int) -> UserProfile | None:
        return await self.get(user_id)

    async def create_or_update(self, user_id: int, **kwargs) -> UserProfile:
        profile = await self.get(user_id)
        if profile is None:
            return await self.create(user_id=user_id, **kwargs)
        return await self.update(profile, **kwargs)
