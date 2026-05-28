import logging

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import STATUS_EMOJI, STATUS_LABELS, UserStatusEnum
from app.models.team import Team
from app.repositories.status import StatusRepository
from app.repositories.team import TeamRepository

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, session: AsyncSession, bot: Bot):
        self.session = session
        self.bot = bot
        self.team_repo = TeamRepository(session)
        self.status_repo = StatusRepository(session)

    async def notify_team_status_change(
        self,
        team_id: int,
        changed_user_id: int,
        new_status: UserStatusEnum,
    ) -> None:
        """Notify team members about a status change (gentle, non-intrusive)."""
        members = await self.team_repo.get_team_members(team_id)

        # Check if this is a good sync moment
        statuses = await self.status_repo.get_team_active_statuses(team_id)
        active_count = sum(
            1 for s in statuses
            if s.status in (UserStatusEnum.GRINDING, UserStatusEnum.CHILLING)
        )

        # Only notify when there's meaningful overlap
        if active_count < 2 or len(members) < 2:
            return

        ratio = active_count / len(members)
        if ratio < 0.5:
            return

        emoji = STATUS_EMOJI[new_status]
        label = STATUS_LABELS[new_status]

        # Build notification message
        if ratio >= 0.8:
            text = (
                f"Похоже, сейчас хороший момент синкнуться 👀\n\n"
                f"{active_count}/{len(members)} готовы к работе!"
            )
        else:
            text = f"{emoji} {label}: {active_count} из {len(members)} онлайн"

        # Send to all team members except the one who changed status
        for member in members:
            if member.id == changed_user_id:
                continue
            try:
                await self.bot.send_message(
                    chat_id=member.telegram_id,
                    text=text,
                )
            except Exception as e:
                logger.warning(f"Failed to notify user {member.telegram_id}: {e}")

    async def notify_global_status_change(
        self,
        changed_user_id: int,
        new_status: UserStatusEnum,
        online_count: int,
    ) -> None:
        """Send a gentle heads-up when someone starts grinding and others are too."""
        if new_status != UserStatusEnum.GRINDING or online_count < 2:
            return

        text = f"Сейчас фигачат {online_count} человек ⚡\nХорошее время для синка!"
        # This could be sent to a public channel or matching users
        # For MVP, we'll use this in direct status responses
