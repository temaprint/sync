from sqlalchemy.ext.asyncio import AsyncSession

from app.core.sync_score import SyncResult, calculate_sync_score, format_sync_message
from app.models.enums import UserStatusEnum
from app.models.user import User
from app.repositories.status import StatusRepository
from app.repositories.team import TeamRepository
from app.repositories.user import UserRepository


class SyncService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.status_repo = StatusRepository(session)
        self.team_repo = TeamRepository(session)

    async def get_sync_score_for_user(self, user: User) -> SyncResult:
        """Calculate sync score for a user against everyone else."""
        # Get user's current status
        current_status = await self.status_repo.get_current_status(user.id)
        user_status = current_status.status if current_status else None

        # Get user's profile data
        user_active_time = user.profile.active_time if user.profile else None

        # Get all other users with active statuses
        all_statuses = await self.status_repo.count_active()
        online_users = await self.user_repo.get_users_with_active_status()

        others = []
        for other in online_users:
            if other.id == user.id:
                continue
            other_status = await self.status_repo.get_current_status(other.id)
            others.append({
                "tz": other.timezone,
                "active_time": other.profile.active_time if other.profile else None,
                "status": other_status.status if other_status else None,
            })

        return calculate_sync_score(
            user_tz=user.timezone,
            user_active_time=user_active_time,
            user_status=user_status,
            others=others,
        )

    async def get_team_sync_score(self, team_id: int, user: User) -> SyncResult:
        """Calculate sync score within a team."""
        current_status = await self.status_repo.get_current_status(user.id)
        user_status = current_status.status if current_status else None
        user_active_time = user.profile.active_time if user.profile else None

        team_members = await self.team_repo.get_team_members(team_id)
        others = []

        for member in team_members:
            if member.id == user.id:
                continue
            member_status = await self.status_repo.get_current_status(member.id)
            others.append({
                "tz": member.timezone,
                "active_time": member.profile.active_time if member.profile else None,
                "status": member_status.status if member_status else None,
            })

        return calculate_sync_score(
            user_tz=user.timezone,
            user_active_time=user_active_time,
            user_status=user_status,
            others=others,
        )

    async def format_sync_for_user(self, user: User) -> str:
        """Get formatted sync message for a user."""
        result = await self.get_sync_score_for_user(user)
        current_status = await self.status_repo.get_current_status(user.id)
        status = current_status.status if current_status else None
        return format_sync_message(result, status)

    async def should_notify_sync(self, team_id: int) -> bool:
        """Check if a sync notification should be sent for this team."""
        statuses = await self.status_repo.get_team_active_statuses(team_id)
        if len(statuses) < 2:
            return False

        active_count = sum(
            1 for s in statuses
            if s.status in (UserStatusEnum.GRINDING, UserStatusEnum.CHILLING)
        )
        # Notify when >50% of team is active
        return active_count / len(statuses) >= 0.5
