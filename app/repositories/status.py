from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import UserStatusEnum
from app.models.status import UserStatus
from app.models.user import User
from app.repositories.base import BaseRepository


class StatusRepository(BaseRepository[UserStatus]):
    def __init__(self, session: AsyncSession):
        super().__init__(UserStatus, session)

    async def set_status(
        self,
        user_id: int,
        status: UserStatusEnum,
        note: str | None = None,
    ) -> UserStatus:
        from app.models.enums import STATUS_TTL

        ttl = STATUS_TTL.get(status, timedelta(hours=24))
        return await self.create(
            user_id=user_id,
            status=status,
            note=note,
            expires_at=datetime.now(timezone.utc) + ttl,
        )

    async def get_current_status(self, user_id: int) -> UserStatus | None:
        stmt = (
            select(UserStatus)
            .where(UserStatus.user_id == user_id)
            .order_by(UserStatus.set_at.desc())
            .limit(1)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_team_active_statuses(self, team_id: int) -> list[UserStatus]:
        """Get the latest active status for each member of a team."""
        from app.models.team import TeamMember

        # Get team member IDs
        members_stmt = select(TeamMember.user_id).where(TeamMember.team_id == team_id)
        members_result = await self.session.execute(members_stmt)
        member_ids = [row[0] for row in members_result.all()]

        if not member_ids:
            return []

        # Get latest status for each member using distinct on
        statuses = []
        for uid in member_ids:
            stmt = (
                select(UserStatus)
                .where(UserStatus.user_id == uid)
                .order_by(UserStatus.set_at.desc())
                .limit(1)
            )
            result = await self.session.execute(stmt)
            status = result.scalar_one_or_none()
            if status:
                statuses.append(status)

        return statuses

    async def count_by_status(self, status: UserStatusEnum) -> int:
        now = datetime.now(timezone.utc)
        # Count users whose latest status matches
        subq = (
            select(UserStatus.user_id, UserStatus.status)
            .distinct(UserStatus.user_id)
            .order_by(UserStatus.user_id, UserStatus.set_at.desc())
            .subquery()
        )
        stmt = select(subq.c.user_id).where(subq.c.status == status.value)
        result = await self.session.execute(stmt)
        return len(result.all())

    async def count_active(self) -> dict[str, int]:
        """Count users by each status type."""
        counts = {}
        for status in UserStatusEnum:
            counts[status.value] = await self.count_by_status(status)
        return counts
