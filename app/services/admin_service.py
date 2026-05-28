from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import (
    ACTIVE_TIME_LABELS,
    FOCUS_AREA_LABELS,
    STATUS_LABELS,
    UserStatusEnum,
)
from app.models.profile import UserProfile
from app.models.status import UserStatus
from app.models.team import Team, TeamMember
from app.models.user import User


class AdminService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_total_users(self) -> int:
        result = await self.session.execute(select(func.count(User.id)))
        return result.scalar_one()

    async def get_onboarded_users(self) -> int:
        result = await self.session.execute(
            select(func.count(UserProfile.user_id)).where(
                UserProfile.onboarding_completed == True  # noqa: E712
            )
        )
        return result.scalar_one()

    async def get_new_users_today(self) -> int:
        since = datetime.now(timezone.utc) - timedelta(hours=24)
        result = await self.session.execute(
            select(func.count(User.id)).where(User.created_at >= since)
        )
        return result.scalar_one()

    async def get_new_users_week(self) -> int:
        since = datetime.now(timezone.utc) - timedelta(days=7)
        result = await self.session.execute(
            select(func.count(User.id)).where(User.created_at >= since)
        )
        return result.scalar_one()

    async def get_status_distribution(self) -> dict[str, int]:
        """Current status distribution across all users."""
        # Get latest status per user
        subq = (
            select(UserStatus.user_id, UserStatus.status)
            .distinct(UserStatus.user_id)
            .order_by(UserStatus.user_id, UserStatus.set_at.desc())
            .subquery()
        )
        stmt = select(subq.c.status, func.count(subq.c.user_id)).group_by(subq.c.status)
        result = await self.session.execute(stmt)
        return {row[0]: row[1] for row in result.all()}

    async def get_focus_distribution(self) -> dict[str, int]:
        stmt = select(UserProfile.focus_area, func.count()).group_by(UserProfile.focus_area)
        result = await self.session.execute(stmt)
        return {
            FOCUS_AREA_LABELS.get(row[0], str(row[0])): row[1]
            for row in result.all()
            if row[0] is not None
        }

    async def get_active_time_distribution(self) -> dict[str, int]:
        stmt = select(UserProfile.active_time, func.count()).group_by(UserProfile.active_time)
        result = await self.session.execute(stmt)
        return {
            ACTIVE_TIME_LABELS.get(row[0], str(row[0])): row[1]
            for row in result.all()
            if row[0] is not None
        }

    async def get_teams_stats(self) -> dict:
        total = await self.session.execute(select(func.count(Team.id)))
        total_members = await self.session.execute(select(func.count(TeamMember.user_id)))
        return {
            "teams": total.scalar_one(),
            "memberships": total_members.scalar_one(),
        }

    async def get_recent_users(self, limit: int = 10) -> list[User]:
        stmt = select(User).order_by(User.created_at.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_status_changes_today(self) -> int:
        since = datetime.now(timezone.utc) - timedelta(hours=24)
        result = await self.session.execute(
            select(func.count(UserStatus.id)).where(UserStatus.set_at >= since)
        )
        return result.scalar_one()

    async def get_total_status_changes(self) -> int:
        result = await self.session.execute(select(func.count(UserStatus.id)))
        return result.scalar_one()

    async def get_team_details(self) -> list[dict]:
        """Get all teams with member counts."""
        stmt = (
            select(
                Team.id,
                Team.name,
                Team.slug,
                func.count(TeamMember.user_id).label("members"),
            )
            .outerjoin(TeamMember)
            .group_by(Team.id, Team.name, Team.slug)
            .order_by(func.count(TeamMember.user_id).desc())
        )
        result = await self.session.execute(stmt)
        return [
            {"name": row.name, "slug": row.slug, "members": row.members}
            for row in result.all()
        ]

    async def get_hourly_activity(self) -> dict[int, int]:
        """Status changes by hour (last 7 days)."""
        since = datetime.now(timezone.utc) - timedelta(days=7)
        stmt = (
            select(func.extract("hour", UserStatus.set_at).label("h"), func.count())
            .where(UserStatus.set_at >= since)
            .group_by("h")
            .order_by("h")
        )
        result = await self.session.execute(stmt)
        return {int(row[0]): row[1] for row in result.all()}

    async def get_full_stats(self) -> str:
        """Format all stats into one message."""
        total = await self.get_total_users()
        onboarded = await self.get_onboarded_users()
        new_today = await self.get_new_users_today()
        new_week = await self.get_new_users_week()
        total_activations = await self.get_total_status_changes()
        changes_today = await self.get_status_changes_today()
        statuses = await self.get_status_distribution()
        focus = await self.get_focus_distribution()
        active_time = await self.get_active_time_distribution()
        teams_stats = await self.get_teams_stats()
        team_details = await self.get_team_details()

        conversion = f"{onboarded}/{total}" if total > 0 else "0"
        conv_pct = f"{onboarded / total * 100:.0f}%" if total > 0 else "0%"

        lines = [
            "📊 <b>SyncBot — Статистика</b>\n",
            f"<b>Активация</b>",
            f"  Всего /start: {total}",
            f"  Онбординг: {conversion} ({conv_pct})",
            f"  Новых за 24ч: {new_today}",
            f"  Новых за неделю: {new_week}",
            f"\n<b>Активность</b>",
            f"  Всего смен статусов: {total_activations}",
            f"  Смен за 24ч: {changes_today}",
        ]

        if statuses:
            lines.append(f"\n<b>Статусы сейчас</b>")
            for status_val, count in statuses.items():
                try:
                    label = STATUS_LABELS[UserStatusEnum(status_val)]
                except ValueError:
                    label = status_val
                lines.append(f"  {label}: {count}")

        if focus:
            lines.append(f"\n<b>Сферы</b>")
            for area, count in sorted(focus.items(), key=lambda x: -x[1]):
                lines.append(f"  {area}: {count}")

        if active_time:
            lines.append(f"\n<b>Активное время</b>")
            for time_label, count in sorted(active_time.items(), key=lambda x: -x[1]):
                lines.append(f"  {time_label}: {count}")

        lines.append(f"\n<b>Команды ({teams_stats['teams']})</b>")
        if team_details:
            for t in team_details:
                lines.append(f"  {t['name']} — {t['members']} чел. (/{t['slug']})")
        else:
            lines.append("  Пока нет команд")

        return "\n".join(lines)

    async def format_recent_users(self, limit: int = 10) -> str:
        users = await self.get_recent_users(limit)
        if not users:
            return "Пользователей пока нет"

        lines = [f"👤 <b>Последние {len(users)} пользователей</b>\n"]
        for u in users:
            name = u.first_name or u.username or "Аноним"
            username = f"@{u.username}" if u.username else ""
            created = u.created_at.strftime("%d.%m %H:%M") if u.created_at else "?"
            onboarded = "✅" if u.profile and u.profile.onboarding_completed else "❌"
            lines.append(f"  {onboarded} {name} {username} — {created}")

        return "\n".join(lines)

    async def format_hourly_activity(self) -> str:
        hourly = await self.get_hourly_activity()
        if not hourly:
            return "Активности за неделю пока нет"

        lines = ["📈 <b>Активность по часам (7 дней)</b>\n"]

        max_val = max(hourly.values()) if hourly else 1
        for hour in range(24):
            count = hourly.get(hour, 0)
            bar_len = int(count / max_val * 15) if max_val > 0 else 0
            bar = "█" * bar_len
            lines.append(f"  {hour:02d}:00 {bar} {count}")

        return "\n".join(lines)
