from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.fsm import ProfileEditStates
from app.bot.keyboards.inline import profile_inline_keyboard
from app.bot.keyboards.reply import (
    onboarding_active_days_keyboard,
    onboarding_active_time_keyboard,
    onboarding_focus_keyboard,
    onboarding_work_style_keyboard,
)
from app.bot.templates.messages import NOT_REGISTERED, breadcrumb, format_profile
from app.db.session import async_session_factory
from app.repositories.team import TeamRepository
from app.services.team_service import TeamService
from app.services.user_service import UserService

router = Router()

# Maps: button text → enum value (same as in start.py onboarding)
_ACTIVE_TIME_MAP = {
    "🌅 Утро": "morning",
    "☀️ День": "daytime",
    "🌆 Вечер": "evening",
    "🌙 Ночь": "night",
}

_ACTIVE_DAYS_MAP = {
    "📅 Будни": "weekdays",
    "🎊 Выходные": "weekends",
    "🔄 Всегда": "always",
}

_FOCUS_MAP = {
    "🗡 Леонардо": "leonardo",
    "🔧 Донателло": "donatello",
    "🍕 Микеланджело": "michelangelo",
    "💪 Рафаэль": "raphael",
    "🧙 Сплинтер": "splinter",
}

_WORK_STYLE_MAP = {
    "✍️ Чепятать": "silent",
    "🎬 Видосить": "brainstorm",
    "🐸 Мемить": "chatting",
    "🎯 Accountability": "accountability",
}


@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message):
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

        text = format_profile(user)

        # Get current status
        status = await svc.get_current_status(user.id)
        if status:
            from app.models.enums import STATUS_EMOJI, STATUS_LABELS

            text += f"\n\n{STATUS_EMOJI[status.status]} Сейчас: {STATUS_LABELS[status.status]}"

        # Show team call links
        team_svc = TeamService(session)
        teams = await team_svc.get_user_teams(user)
        if teams:
            text += "\n\n🔗 <b>Ссылки на созвон:</b>"
            for team in teams:
                link = team.call_link or "не задана"
                text += f"\n  {team.name}: {link}"

        await message.answer(
            breadcrumb("Профиль") + text,
            reply_markup=profile_inline_keyboard(),
        )


@router.callback_query(F.data == "profile:edit")
async def edit_profile(callback: CallbackQuery):
    from app.bot.keyboards.inline import _back_button, _home_button
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🕐 Часовой пояс", callback_data="edit:tz")],
        [InlineKeyboardButton(text="🌅 Активное время", callback_data="edit:time")],
        [InlineKeyboardButton(text="📅 Дни", callback_data="edit:days")],
        [InlineKeyboardButton(text="🗡 Сфера", callback_data="edit:focus")],
        [InlineKeyboardButton(text="🎨 Стиль работы", callback_data="edit:style")],
        [InlineKeyboardButton(text="📝 Био", callback_data="edit:bio")],
        [_back_button("profile:back"), _home_button()],
    ])
    try:
        await callback.message.edit_text(
            breadcrumb("Профиль", "Редактирование") + "Что меняем?",
            reply_markup=keyboard,
        )
    except Exception:
        await callback.message.answer(
            breadcrumb("Профиль", "Редактирование") + "Что меняем?",
            reply_markup=keyboard,
        )
    await callback.answer()


@router.callback_query(F.data == "profile:back")
async def profile_back(callback: CallbackQuery):
    await callback.message.delete_reply_markup()
    await callback.answer()


# --- Edit timezone ---

@router.callback_query(F.data == "edit:tz")
async def edit_tz_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Напиши свой часовой пояс (например: Europe/Berlin, Asia/Tokyo, UTC+3):"
    )
    await state.set_state(ProfileEditStates.timezone)
    await callback.answer()


@router.message(ProfileEditStates.timezone)
async def edit_tz_save(message: Message, state: FSMContext):
    tz = message.text.strip()
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_timezone(user.id, tz)
    await state.clear()
    await message.answer(f"✅ Часовой пояс обновлён: {tz}")


# --- Edit active time ---

@router.callback_query(F.data == "edit:time")
async def edit_time_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выбери активное время:",
        reply_markup=onboarding_active_time_keyboard(),
    )
    await state.set_state(ProfileEditStates.active_time)
    await callback.answer()


@router.message(ProfileEditStates.active_time)
async def edit_time_save(message: Message, state: FSMContext):
    val = _ACTIVE_TIME_MAP.get(message.text)
    if not val:
        await message.answer("Выбери один из вариантов ниже 👇")
        return
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_profile(user.id, active_time=val)
    await state.clear()
    await message.answer("✅ Активное время обновлено")


# --- Edit active days ---

@router.callback_query(F.data == "edit:days")
async def edit_days_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выбери дни:",
        reply_markup=onboarding_active_days_keyboard(),
    )
    await state.set_state(ProfileEditStates.active_days)
    await callback.answer()


@router.message(ProfileEditStates.active_days)
async def edit_days_save(message: Message, state: FSMContext):
    val = _ACTIVE_DAYS_MAP.get(message.text)
    if not val:
        await message.answer("Выбери один из вариантов ниже 👇")
        return
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_profile(user.id, active_days=val)
    await state.clear()
    await message.answer("✅ Дни обновлены")


# --- Edit focus area ---

@router.callback_query(F.data == "edit:focus")
async def edit_focus_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выбери сферу:",
        reply_markup=onboarding_focus_keyboard(),
    )
    await state.set_state(ProfileEditStates.focus_area)
    await callback.answer()


@router.message(ProfileEditStates.focus_area)
async def edit_focus_save(message: Message, state: FSMContext):
    val = _FOCUS_MAP.get(message.text)
    if not val:
        await message.answer("Выбери один из вариантов ниже 👇")
        return
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_profile(user.id, focus_area=val)
    await state.clear()
    await message.answer("✅ Сфера обновлена")


# --- Edit work style ---

@router.callback_query(F.data == "edit:style")
async def edit_style_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "Выбери стиль работы:",
        reply_markup=onboarding_work_style_keyboard(),
    )
    await state.set_state(ProfileEditStates.work_style)
    await callback.answer()


@router.message(ProfileEditStates.work_style)
async def edit_style_save(message: Message, state: FSMContext):
    val = _WORK_STYLE_MAP.get(message.text)
    if not val:
        await message.answer("Выбери один из вариантов ниже 👇")
        return
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_profile(user.id, work_style=val)
    await state.clear()
    await message.answer("✅ Стиль работы обновлён")


# --- Edit bio ---

@router.callback_query(F.data == "edit:bio")
async def edit_bio_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Напиши кратко о себе (или отправь /clear чтобы убрать):")
    await state.set_state(ProfileEditStates.bio)
    await callback.answer()


@router.message(Command("clear"), ProfileEditStates.bio)
async def edit_bio_clear(message: Message, state: FSMContext):
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_profile(user.id, bio="")
    await state.clear()
    await message.answer("✅ Био очищено")


@router.message(ProfileEditStates.bio)
async def edit_bio_save(message: Message, state: FSMContext):
    bio = message.text.strip()[:500]
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if user:
            await svc.update_profile(user.id, bio=bio)
    await state.clear()
    await message.answer("✅ Био обновлено")
