import re

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team
from app.models.user import User
from app.repositories.team import TeamRepository


class TeamService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.team_repo = TeamRepository(session)

    @staticmethod
    def _make_slug(name: str) -> str:
        slug = name.lower().strip()
        slug = re.sub(r"[^\w\s-]", "", slug)
        slug = re.sub(r"[\s_]+", "-", slug)
        return slug[:50] or "team"

    async def create_team(self, name: str, creator: User) -> Team:
        slug = self._make_slug(name)
        # Ensure unique slug
        existing = await self.team_repo.get_by_slug(slug)
        if existing:
            from hashlib import md5

            slug = f"{slug}-{md5(name.encode()).hexdigest()[:6]}"

        team = await self.team_repo.create_team(
            name=name, slug=slug, created_by=creator.id
        )
        await self.session.commit()
        return team

    async def join_team(self, team_id: int, user: User) -> bool:
        if await self.team_repo.is_member(team_id, user.id):
            return False
        await self.team_repo.add_member(team_id, user.id)
        await self.session.commit()
        return True

    async def leave_team(self, team_id: int, user: User) -> bool:
        if not await self.team_repo.is_member(team_id, user.id):
            return False
        await self.team_repo.remove_member(team_id, user.id)
        await self.session.commit()
        return True

    async def get_user_teams(self, user: User) -> list[Team]:
        return await self.team_repo.get_user_teams(user.id)

    async def get_team_members(self, team_id: int) -> list[User]:
        return await self.team_repo.get_team_members(team_id)

    async def get_team_by_slug(self, slug: str) -> Team | None:
        return await self.team_repo.get_by_slug(slug)
