from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.fsm import OnboardingStates
from app.bot.keyboards.reply import (
    main_keyboard,
    onboarding_active_days_keyboard,
    onboarding_active_time_keyboard,
    onboarding_focus_keyboard,
    onboarding_timezone_keyboard,
    onboarding_work_style_keyboard,
)
from app.bot.templates.messages import (
    ONBOARDING_ACTIVE_DAYS,
    ONBOARDING_ACTIVE_TIME,
    ONBOARDING_DONE,
    ONBOARDING_FOCUS,
    ONBOARDING_GREETING,
    ONBOARDING_TIMEZONE,
    ONBOARDING_WORK_STYLE,
    STATUS_CHANGED,
    NOT_REGISTERED,
)
from app.core.timezone import guess_timezone_from_offset
from app.db.session import async_session_factory
from app.models.enums import (
    ActiveDaysEnum,
    ActiveTimeEnum,
    FocusAreaEnum,
    UserStatusEnum,
    WorkStyleEnum,
)
from app.services.user_service import UserService

router = Router()


# Time/Day/Focus/Style mappings from button text
_ACTIVE_TIME_MAP = {
    "🌅 Утро": ActiveTimeEnum.MORNING,
    "☀️ День": ActiveTimeEnum.DAYTIME,
    "🌆 Вечер": ActiveTimeEnum.EVENING,
    "🌙 Ночь": ActiveTimeEnum.NIGHT,
}

_ACTIVE_DAYS_MAP = {
    "📅 Будни": ActiveDaysEnum.WEEKDAYS,
    "🎊 Выходные": ActiveDaysEnum.WEEKENDS,
    "🔄 Всегда": ActiveDaysEnum.ALWAYS,
}

_FOCUS_MAP = {
    "🗡 Леонардо": FocusAreaEnum.LEONARDO,
    "🔧 Донателло": FocusAreaEnum.DONATELLO,
    "🍕 Микеланджело": FocusAreaEnum.MICHELANGELO,
    "💪 Рафаэль": FocusAreaEnum.RAPHAEL,
    "🧙 Сплинтер": FocusAreaEnum.SPLINTER,
}

_WORK_STYLE_MAP = {
    "✍️ Чепятать": WorkStyleEnum.SILENT,
    "🎬 Видосить": WorkStyleEnum.BRAINSTORM,
    "🐸 Мемить": WorkStyleEnum.CHATTING,
    "🎯 Accountability": WorkStyleEnum.ACCOUNTABILITY,
}


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    # Handle deep links: /start join_<slug>
    args = message.text.strip().split(maxsplit=1)
    deep_link = args[1] if len(args) > 1 else None

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if user and user.profile and user.profile.onboarding_completed:
            # Existing user — process invite link if present
            if deep_link and deep_link.startswith("join_"):
                slug = deep_link[5:]
                from app.services.team_service import TeamService

                team_svc = TeamService(session)
                team = await team_svc.get_team_by_slug(slug)
                if team:
                    joined = await team_svc.join_team(team.id, user)
                    if joined:
                        await message.answer(
                            f"Добро пожаловать в \"{team.name}\"! 🙌\n\n"
                            f"Теперь ты видишь статус команды в разделе 🔗 Команда",
                            reply_markup=main_keyboard(),
                        )
                    else:
                        await message.answer(
                            f"Ты уже в \"{team.name}\" 😄",
                            reply_markup=main_keyboard(),
                        )
                else:
                    await message.answer(
                        "Команда не найдена 🤷\nВозможно, ссылка устарела.",
                        reply_markup=main_keyboard(),
                    )
            else:
                await message.answer(
                    "С возвращением! 👋\n\nВыбирай статус и погнали!",
                    reply_markup=main_keyboard(),
                )
            return

        # New user — save deep link for later, start onboarding
        if deep_link and deep_link.startswith("join_"):
            await state.update_data(pending_team_slug=deep_link[5:])

        user = await svc.get_or_create_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )

        await message.answer(ONBOARDING_GREETING)
        await message.answer(
            ONBOARDING_TIMEZONE,
            reply_markup=onboarding_timezone_keyboard(),
        )
        await state.set_state(OnboardingStates.timezone)


@router.message(OnboardingStates.timezone, F.text == "📍 Определить автоматически")
async def onboarding_timezone_auto(message: Message, state: FSMContext):
    # Try to guess from user's locale or just use a reasonable default
    # Telegram doesn't give us exact timezone, so we use the offset
    # For now, just try to use user's language_code as a hint
    offset = 2  # Default UTC+2 (Kyiv) for Russian-speaking users
    tz = guess_timezone_from_offset(offset)
    await state.update_data(tz=tz)
    await message.answer(
        f"Определил: {tz} ✅\n\n{ONBOARDING_ACTIVE_TIME}",
        reply_markup=onboarding_active_time_keyboard(),
    )
    await state.set_state(OnboardingStates.active_time)


@router.message(OnboardingStates.timezone, F.text.startswith("Europe/"))
async def onboarding_timezone_selected(message: Message, state: FSMContext):
    tz = message.text.strip().split(" ")[0]  # Remove emoji prefix if any
    # Clean up any emoji prefix
    for prefix in ["🇺🇦", "🇷🇺", " "]:
        tz = tz.replace(prefix, "")
    tz = tz.strip()

    await state.update_data(tz=tz)
    await message.answer(
        f"Записал: {tz} ✅\n\n{ONBOARDING_ACTIVE_TIME}",
        reply_markup=onboarding_active_time_keyboard(),
    )
    await state.set_state(OnboardingStates.active_time)


@router.message(OnboardingStates.timezone, F.text == "🌏 Другой...")
async def onboarding_timezone_custom(message: Message, state: FSMContext):
    await message.answer(
        "Напиши свой часовой пояс в формате Europe/London, Asia/Tokyo и т.д.\n"
        "Или просто скажи сколько часов от UTC (например, +3)"
    )


@router.message(OnboardingStates.timezone)
async def onboarding_timezone_text(message: Message, state: FSMContext):
    text = message.text.strip()
    if text.startswith("+") or text.startswith("-"):
        try:
            offset = int(text)
            tz = guess_timezone_from_offset(offset)
        except ValueError:
            tz = "UTC"
    else:
        tz = text

    await state.update_data(tz=tz)
    await message.answer(
        f"Записал: {tz} ✅\n\n{ONBOARDING_ACTIVE_TIME}",
        reply_markup=onboarding_active_time_keyboard(),
    )
    await state.set_state(OnboardingStates.active_time)


@router.message(OnboardingStates.active_time)
async def onboarding_active_time(message: Message, state: FSMContext):
    time_enum = _ACTIVE_TIME_MAP.get(message.text)
    if not time_enum:
        await message.answer("Выбери один из вариантов ниже 👇")
        return

    await state.update_data(active_time=time_enum)
    await message.answer(
        ONBOARDING_ACTIVE_DAYS,
        reply_markup=onboarding_active_days_keyboard(),
    )
    await state.set_state(OnboardingStates.active_days)


@router.message(OnboardingStates.active_days)
async def onboarding_active_days(message: Message, state: FSMContext):
    days_enum = _ACTIVE_DAYS_MAP.get(message.text)
    if not days_enum:
        await message.answer("Выбери один из вариантов ниже 👇")
        return

    await state.update_data(active_days=days_enum)
    await message.answer(
        ONBOARDING_FOCUS,
        reply_markup=onboarding_focus_keyboard(),
    )
    await state.set_state(OnboardingStates.focus_area)


@router.message(OnboardingStates.focus_area)
async def onboarding_focus(message: Message, state: FSMContext):
    focus_enum = _FOCUS_MAP.get(message.text)
    if not focus_enum:
        await message.answer("Выбери один из вариантов ниже 👇")
        return

    await state.update_data(focus_area=focus_enum)
    await message.answer(
        ONBOARDING_WORK_STYLE,
        reply_markup=onboarding_work_style_keyboard(),
    )
    await state.set_state(OnboardingStates.work_style)


@router.message(OnboardingStates.work_style)
async def onboarding_work_style(message: Message, state: FSMContext):
    style_enum = _WORK_STYLE_MAP.get(message.text)
    if not style_enum:
        await message.answer("Выбери один из вариантов ниже 👇")
        return

    data = await state.get_data()

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if not user:
            await message.answer("Что-то пошло не так. Попробуй /start ещё раз.")
            await state.clear()
            return

        # Update timezone
        if "tz" in data:
            await svc.update_timezone(user.id, data["tz"])

        # Update profile
        await svc.update_profile(
            user_id=user.id,
            active_time=data.get("active_time"),
            active_days=data.get("active_days"),
            focus_area=data.get("focus_area"),
            work_style=style_enum,
            onboarding_completed=True,
        )

        # Set initial status
        await svc.set_status(user.id, UserStatusEnum.CHILLING)

        # Auto-join team if came via invite link
        pending_slug = data.get("pending_team_slug")
        if pending_slug:
            from app.services.team_service import TeamService

            team_svc = TeamService(session)
            team = await team_svc.get_team_by_slug(pending_slug)
            if team:
                await team_svc.join_team(team.id, user)
                await message.answer(
                    f"Кстати, ты уже в команде \"{team.name}\"! 🙌",
                )

    await state.clear()
    await message.answer(
        ONBOARDING_DONE,
        reply_markup=main_keyboard(),
    )
