# --- Navigation ---

HOME_MENU = "🏠 <b>Главное меню</b>\n\nИспользуй кнопки ниже:"


def breadcrumb(*parts: str) -> str:
    """Format breadcrumb: 🏠 > Part1 > Part2"""
    crumbs = ["🏠"] + list(parts)
    return " > ".join(crumbs) + "\n\n"


from app.models.enums import (
    ACTIVE_TIME_LABELS,
    FOCUS_AREA_LABELS,
    STATUS_EMOJI,
    STATUS_LABELS,
    SYNC_VOTE_LABELS,
    WORK_STYLE_LABELS,
    SyncProposalStatus,
    SyncVoteOption,
    UserStatusEnum,
)

# --- Onboarding ---

ONBOARDING_GREETING = (
    "Привет! 👋\n\n"
    "Это SyncBot — мы помогаем находить людей для совместной работы.\n"
    "Давай настроим тебя за 30 секунд."
)

ONBOARDING_TIMEZONE = "📍 Ты откуда по времени?"

ONBOARDING_ACTIVE_TIME = (
    "🕐 Когда ты обычно работаешь?\n\n"
    "Выбери своё активное время:"
)

ONBOARDING_ACTIVE_DAYS = "📅 Когда ты обычно работаешь?"

ONBOARDING_FOCUS = "🐢 Ты кто из черепашек?"

ONBOARDING_WORK_STYLE = "🎨 Как обычно создаёшь?"

ONBOARDING_DONE = (
    "Готово! 🎉\n\n"
    "Теперь можешь:\n"
    "⚡ Менять статус одним тапом\n"
    "👀 Видеть кто онлайн\n"
    "🔄 Находить лучшее окно для синка\n\n"
    "Добро пожаловать! Начинай — жми ⚡ когда готов фигачить."
)

# --- Status ---

STATUS_CHANGED = {
    UserStatusEnum.GRINDING: "Погнали! ⚡",
    UserStatusEnum.CHILLING: "Чилл-зона 🛋",
    UserStatusEnum.LATER: "Окей, подождём ⏳",
    UserStatusEnum.OFFLINE: "Отдыхаем! До следующего раза 🌙",
}


def status_changed_message(status: UserStatusEnum, online_count: int = 0) -> str:
    msg = STATUS_CHANGED.get(status, "Статус обновлён")
    if status == UserStatusEnum.GRINDING and online_count > 0:
        msg = f"Сейчас фигачат {online_count} человек ⚡\nХорошее время!"
    elif status == UserStatusEnum.CHILLING and online_count > 0:
        msg = f"Чилл-зона 🛋\nЕщё {online_count} человек в таком же вайбе"
    return msg


# --- Who's online ---

WHO_ONLINE_HEADER = "👀 Кто сейчас онлайн:\n\n"


def format_online_list(users: list) -> str:
    if not users:
        return "Пока тихо... 🌙\nНо это нормально — народ подтянется!"

    lines = [WHO_ONLINE_HEADER]
    grinding = []
    chilling = []

    for user, status in users:
        emoji = STATUS_EMOJI.get(status, "⚪")
        name = user.first_name or user.username or "Аноним"
        line = f"{emoji} {name}"
        if status == UserStatusEnum.GRINDING:
            grinding.append(line)
        elif status == UserStatusEnum.CHILLING:
            chilling.append(line)

    if grinding:
        lines.append("⚡ Фигачат:")
        lines.extend(f"  {g}" for g in grinding)
        lines.append("")

    if chilling:
        lines.append("🛋 Чиллят:")
        lines.extend(f"  {c}" for c in chilling)

    return "\n".join(lines)


# --- Sync ---

SYNC_NOBODY = "Пока никого рядом 👀\nНо народ подтянется!"

SYNC_WINDOW_OPEN = "Идеальное окно синка открылось! 👀"

HIGH_SYNC = (
    "Похоже, сейчас хороший момент синкнуться 👀\n\n"
    "{ready_count} человек тоже в деле!"
)

SYNC_CHOOSE_TARGET = (
    "🔄 <b>Синк</b>\n\n"
    "С кем синхронизируемся?"
)

SYNC_VOTE_REQUEST = (
    "⏰ <b>Синк-предложение!</b>\n\n"
    "{proposer} предлагает синкнуться.\n"
    "Когда удобно?"
)

SYNC_VOTED = "✅ Голос принят: {option}"

SYNC_WAITING_VOTES = (
    "🔄 <b>Синк запущен!</b>\n\n"
    "Ждём голоса от команды...\n\n"
    "Прогресс: {voted}/{total} проголосовали"
)

SYNC_CONSENSUS = (
    "🎉 <b>Синк состоялся!</b>\n\n"
    "Все договорились: {option}\n\n"
    "🔗 Ссылка на созвон:\n{call_link}"
)

SYNC_CANCELLED_NOT_TODAY = (
    "❌ <b>Синк отменён</b>\n\n"
    "Кто-то ответил «Не сегодня»"
)

SYNC_CANCELLED_NO_CONSENSUS = (
    "❌ <b>Консенсус не достигнут</b>\n\n"
    "Участники выбрали разное время"
)

SYNC_ALREADY_ACTIVE = "У этой команды уже есть активный синк-запрос"

SYNC_NO_CALL_LINK = "⚠️ У команды нет ссылки на созвон. Владелец может добавить её через /setlink <slug> <ссылка>"

SYNC_PROPOSAL_EXPIRED = "⏰ Время голосования истекло"

SYNC_NO_STRANGERS = "Пока нет людей онлайн вне твоих команд 🌙"

# --- Team ---

TEAM_CREATED = 'Команда "{name}" создана! 🎉\n\nSlug: `{slug}`\n\nТеперь можно приглашать людей!'

TEAM_JOINED = 'Добро пожаловать в "{name}"! 🙌'

TEAM_LEFT = 'Ты вышел из "{name}". Пока-пока! 👋'

TEAM_MEMBERS_HEADER = "👥 {name}:\n\n"


def format_team_members(team_name: str, members: list) -> str:
    lines = [TEAM_MEMBERS_HEADER.format(name=team_name)]
    for member, status in members:
        emoji = STATUS_EMOJI.get(status, "⚪")
        name = member.first_name or member.username or "Аноним"
        lines.append(f"  {emoji} {name}")
    return "\n".join(lines)


# --- Profile ---

PROFILE_TEMPLATE = (
    "👤 {name}\n\n"
    "🕐 Активен: {active_time}\n"
    "📅 Дни: {active_days}\n"
    "💼 Сфера: {focus}\n"
    "🤝 Стиль: {style}\n"
    "📍 Часовой пояс: {tz}"
)


def format_profile(user) -> str:
    profile = user.profile
    if not profile:
        return f"👤 {user.first_name or user.username}\n\nПрофиль не заполнен."

    name = user.first_name or user.username or "Аноним"
    return PROFILE_TEMPLATE.format(
        name=name,
        active_time=ACTIVE_TIME_LABELS.get(profile.active_time, "—"),
        active_days=profile.active_days or "—",
        focus=FOCUS_AREA_LABELS.get(profile.focus_area, "—"),
        style=WORK_STYLE_LABELS.get(profile.work_style, "—"),
        tz=user.timezone,
    )


# --- Misc ---

UNKNOWN_COMMAND = "Не понял, но это ок 🤷\nИспользуй кнопки ниже!"

ERROR_MESSAGE = "Что-то пошло не так... Попробуй ещё раз 🔄"

NOT_REGISTERED = (
    "Привет! 👋\n"
    "Сначала нужно пройти быструю настройку.\n"
    "Нажми /start"
)
