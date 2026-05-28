from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.models.enums import SyncVoteOption, UserStatusEnum


def _home_button() -> InlineKeyboardButton:
    return InlineKeyboardButton(text="🏠 Главная", callback_data="nav:home")


def _back_button(callback_data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text="← Назад", callback_data=callback_data)


def status_inline_keyboard(current: UserStatusEnum | None = None) -> InlineKeyboardMarkup:
    """Status selector — current status marked with ✅."""
    statuses = [
        (UserStatusEnum.GRINDING, "⚡ Фигачим", "status:grinding"),
        (UserStatusEnum.CHILLING, "🛋 Сидим пердим", "status:chilling"),
        (UserStatusEnum.LATER, "⏳ Позже", "status:later"),
        (UserStatusEnum.OFFLINE, "❌ Не сегодня", "status:offline"),
    ]

    def label(enum_val, text):
        return f"✅ {text}" if enum_val == current else text

    row1 = [
        InlineKeyboardButton(
            text=label(s[0], s[1]),
            callback_data=s[2],
        )
        for s in statuses[:2]
    ]
    row2 = [
        InlineKeyboardButton(
            text=label(s[0], s[1]),
            callback_data=s[2],
        )
        for s in statuses[2:]
    ]

    return InlineKeyboardMarkup(inline_keyboard=[row1, row2, [_home_button()]])


def team_inline_keyboard(teams: list) -> InlineKeyboardMarkup:
    """Team selection keyboard."""
    buttons = []
    for team in teams:
        buttons.append(
            [InlineKeyboardButton(text=team.name, callback_data=f"team:{team.id}")]
        )
    buttons.append(
        [InlineKeyboardButton(text="➕ Создать команду", callback_data="team:create")]
    )
    buttons.append([_home_button()])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_inline_keyboard(action: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да", callback_data=f"confirm:{action}:yes"),
                InlineKeyboardButton(text="❌ Нет", callback_data=f"confirm:{action}:no"),
            ]
        ]
    )


def profile_inline_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✏️ Редактировать", callback_data="profile:edit"),
            ],
            [_home_button()],
        ]
    )


def admin_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="📊 Статистика", callback_data="admin:stats"),
                InlineKeyboardButton(text="👤 Юзеры", callback_data="admin:users"),
            ],
            [
                InlineKeyboardButton(text="📈 Активность", callback_data="admin:activity"),
            ],
            [_home_button()],
        ]
    )


def team_detail_keyboard(team_id: int, team_slug: str, is_admin: bool = False) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🔗 Поделиться ссылкой", callback_data=f"invite:{team_slug}")],
    ]
    if is_admin:
        buttons.append(
            [InlineKeyboardButton(text="📞 Ссылка на созвон", callback_data=f"team:link:{team_id}")]
        )
    buttons.append(
        [
            InlineKeyboardButton(text="🔄 Обновить", callback_data=f"team:{team_id}"),
            _back_button("nav:teams"),
        ]
    )
    buttons.append([_home_button()])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def sync_target_keyboard() -> InlineKeyboardMarkup:
    """Choose: sync with team or strangers."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👥 Команда", callback_data="sync:team"),
                InlineKeyboardButton(text="🎲 Незнакомцы", callback_data="sync:strangers"),
            ],
            [_home_button()],
        ]
    )


def sync_team_select_keyboard(teams: list) -> InlineKeyboardMarkup:
    """Select a team for sync."""
    buttons = []
    for team in teams:
        buttons.append(
            [InlineKeyboardButton(text=team.name, callback_data=f"sync:start:{team.id}")]
        )
    buttons.append([_back_button("sync:back"), _home_button()])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def sync_vote_keyboard(proposal_id: int) -> InlineKeyboardMarkup:
    """Vote for sync time."""
    options = [
        (SyncVoteOption.NOW, "⚡ Сейчас"),
        (SyncVoteOption.MIN30, "🕐 30 мин"),
        (SyncVoteOption.HOUR1, "🕑 1 час"),
        (SyncVoteOption.NOT_TODAY, "❌ Не сегодня"),
    ]
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=label,
                    callback_data=f"sync:vote:{proposal_id}:{opt.value}",
                )
            ]
            for opt, label in options
        ]
    )


def sync_strangers_keyboard(users: list) -> InlineKeyboardMarkup:
    """List of online strangers with message buttons."""
    buttons = []
    for user in users:
        name = user.first_name or user.username or "Аноним"
        buttons.append(
            [InlineKeyboardButton(text=f"💬 {name}", callback_data=f"sync:msg:{user.id}")]
        )
    buttons.append([_back_button("sync:back"), _home_button()])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
