from dataclasses import dataclass

from app.core.timezone import timezone_overlap_hours
from app.models.enums import UserStatusEnum


@dataclass
class SyncResult:
    score: float  # 0.0 - 1.0
    ready_count: int
    total_count: int
    best_window_minutes: int | None = None
    message: str = ""


def calculate_sync_score(
    user_tz: str,
    user_active_time: str | None,
    user_status: UserStatusEnum | None,
    others: list[dict],
) -> SyncResult:
    """
    Calculate sync compatibility.

    Each 'other' is a dict with keys:
        tz, active_time, status (UserStatusEnum)
    """
    if not others:
        return SyncResult(
            score=0.0,
            ready_count=0,
            total_count=0,
            message="Пока никого рядом 👀",
        )

    total = len(others)
    scores = []

    ready_count = 0
    for other in others:
        # Only count "grinding" and "chilling" as ready
        if other.get("status") in (UserStatusEnum.GRINDING, UserStatusEnum.CHILLING):
            ready_count += 1

        # Timezone overlap weight: 0.4
        tz_score = timezone_overlap_hours(user_tz, other.get("tz", "UTC"))

        # Active time overlap weight: 0.3
        time_score = 1.0 if user_active_time == other.get("active_time") else 0.5

        # Status alignment weight: 0.3
        status_score = 1.0 if user_status == other.get("status") else 0.4

        combined = tz_score * 0.4 + time_score * 0.3 + status_score * 0.3
        scores.append(combined)

    avg_score = sum(scores) / len(scores) if scores else 0.0

    # Determine message based on score
    if avg_score >= 0.8:
        message = "Идеальное окно синка! 🔥"
    elif avg_score >= 0.6:
        message = "Хороший момент синкнуться 👀"
    elif avg_score >= 0.4:
        message = "Народ потихоньку собирается"
    else:
        message = "Пока тихо, но это нормально 🌙"

    # Estimate best window (simplified)
    best_window = None
    if ready_count > 0 and avg_score >= 0.5:
        best_window = 0  # Now is good
    elif total > 0:
        best_window = 60  # ~1 hour estimate

    return SyncResult(
        score=round(avg_score, 2),
        ready_count=ready_count,
        total_count=total,
        best_window_minutes=best_window,
        message=message,
    )


def format_sync_message(result: SyncResult, status: UserStatusEnum | None = None) -> str:
    """Format sync result into a human-readable message."""
    lines = []

    if result.ready_count > 0 and status == UserStatusEnum.GRINDING:
        lines.append(f"Сейчас фигачат {result.ready_count} человек ⚡")
    elif result.ready_count > 0:
        lines.append(f"{result.ready_count} человек готовы к cowork")

    if result.total_count > 0:
        lines.append(f"{result.ready_count}/{result.total_count} готовы")

    lines.append(result.message)

    if result.best_window_minutes == 0:
        lines.append("Сейчас — идеальный момент!")
    elif result.best_window_minutes:
        hours = result.best_window_minutes // 60
        mins = result.best_window_minutes % 60
        if hours > 0:
            lines.append(f"Лучшее окно синка через ~{hours}ч {mins}м")
        else:
            lines.append(f"Лучшее окно синка через ~{mins}м")

    return "\n".join(lines)
