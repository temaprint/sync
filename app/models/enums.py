import enum
from datetime import timedelta


class UserStatusEnum(str, enum.Enum):
    GRINDING = "grinding"  # ⚡ Фигачим
    CHILLING = "chilling"  # 🛋 Сидим пердим
    LATER = "later"  # ⏳ Позже
    OFFLINE = "offline"  # ❌ Не сегодня


class ActiveTimeEnum(str, enum.Enum):
    MORNING = "morning"
    DAYTIME = "daytime"
    EVENING = "evening"
    NIGHT = "night"


class ActiveDaysEnum(str, enum.Enum):
    WEEKDAYS = "weekdays"
    WEEKENDS = "weekends"
    ALWAYS = "always"


class FocusAreaEnum(str, enum.Enum):
    LEONARDO = "leonardo"
    DONATELLO = "donatello"
    MICHELANGELO = "michelangelo"
    RAPHAEL = "raphael"
    SPLINTER = "splinter"


class WorkStyleEnum(str, enum.Enum):
    SILENT = "silent"
    BRAINSTORM = "brainstorm"
    CHATTING = "chatting"
    ACCOUNTABILITY = "accountability"


class TeamRoleEnum(str, enum.Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


class SyncVoteOption(str, enum.Enum):
    NOW = "now"
    MIN30 = "30min"
    HOUR1 = "1hour"
    NOT_TODAY = "not_today"


class SyncProposalStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


SYNC_VOTE_LABELS = {
    SyncVoteOption.NOW: "⚡ Сейчас",
    SyncVoteOption.MIN30: "🕐 Через 30 мин",
    SyncVoteOption.HOUR1: "🕑 Через 1 час",
    SyncVoteOption.NOT_TODAY: "❌ Не сегодня",
}


STATUS_EMOJI = {
    UserStatusEnum.GRINDING: "⚡",
    UserStatusEnum.CHILLING: "🛋",
    UserStatusEnum.LATER: "⏳",
    UserStatusEnum.OFFLINE: "❌",
}

STATUS_LABELS = {
    UserStatusEnum.GRINDING: "Фигачим",
    UserStatusEnum.CHILLING: "Сидим пердим",
    UserStatusEnum.LATER: "Позже",
    UserStatusEnum.OFFLINE: "Не сегодня",
}

STATUS_TTL = {
    UserStatusEnum.GRINDING: timedelta(hours=12),
    UserStatusEnum.CHILLING: timedelta(hours=24),
    UserStatusEnum.LATER: timedelta(hours=6),
    UserStatusEnum.OFFLINE: timedelta(hours=24),
}

ACTIVE_TIME_LABELS = {
    ActiveTimeEnum.MORNING: "🌅 Утро",
    ActiveTimeEnum.DAYTIME: "☀️ День",
    ActiveTimeEnum.EVENING: "🌆 Вечер",
    ActiveTimeEnum.NIGHT: "🌙 Ночь",
}

FOCUS_AREA_LABELS = {
    FocusAreaEnum.LEONARDO: "🗡 Леонардо",
    FocusAreaEnum.DONATELLO: "🔧 Донателло",
    FocusAreaEnum.MICHELANGELO: "🍕 Микеланджело",
    FocusAreaEnum.RAPHAEL: "💪 Рафаэль",
    FocusAreaEnum.SPLINTER: "🧙 Сплинтер",
}

WORK_STYLE_LABELS = {
    WorkStyleEnum.SILENT: "✍️ Чепятать",
    WorkStyleEnum.BRAINSTORM: "🎬 Видосить",
    WorkStyleEnum.CHATTING: "🐸 Мемить",
    WorkStyleEnum.ACCOUNTABILITY: "🎯 Accountability",
}
