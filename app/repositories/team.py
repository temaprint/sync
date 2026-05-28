from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.team import Team, TeamMember
from app.models.user import User
from app.repositories.base import BaseRepository


class TeamRepository(BaseRepository[Team]):
    def __init__(self, session: AsyncSession):
        super().__init__(Team, session)

    async def get_by_slug(self, slug: str) -> Team | None:
        return await self.get_by_field("slug", slug)

    async def create_team(self, name: str, slug: str, created_by: int) -> Team:
        team = await self.create(name=name, slug=slug, created_by=created_by)
        await self.add_member(team.id, created_by, role="owner")
        return team

    async def add_member(
        self, team_id: int, user_id: int, role: str = "member"
    ) -> TeamMember:
        member = TeamMember(team_id=team_id, user_id=user_id, role=role)
        self.session.add(member)
        await self.session.flush()
        return member

    async def remove_member(self, team_id: int, user_id: int) -> None:
        stmt = select(TeamMember).where(
            TeamMember.team_id == team_id, TeamMember.user_id == user_id
        )
        result = await self.session.execute(stmt)
        member = result.scalar_one_or_none()
        if member:
            await self.session.delete(member)
            await self.session.flush()

    async def get_user_teams(self, user_id: int) -> list[Team]:
        stmt = (
            select(Team)
            .join(TeamMember)
            .where(TeamMember.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_team_members(self, team_id: int) -> list[User]:
        stmt = (
            select(User)
            .join(TeamMember)
            .where(TeamMember.team_id == team_id)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def is_member(self, team_id: int, user_id: int) -> bool:
        stmt = select(TeamMember).where(
            TeamMember.team_id == team_id, TeamMember.user_id == user_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None
