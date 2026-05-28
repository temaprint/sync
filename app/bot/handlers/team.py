from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.fsm import TeamCreateStates, TeamEditStates
from app.bot.keyboards.inline import team_detail_keyboard, team_inline_keyboard
from app.bot.templates.messages import (
    NOT_REGISTERED,
    TEAM_CREATED,
    TEAM_JOINED,
    TEAM_LEFT,
    breadcrumb,
    format_team_members,
)
from app.db.session import async_session_factory
from app.models.enums import STATUS_EMOJI, UserStatusEnum
from app.repositories.team import TeamRepository
from app.services.team_service import TeamService
from app.services.user_service import UserService

router = Router()


@router.message(F.text == "🔗 Команда")
async def team_menu(message: Message):
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

        team_svc = TeamService(session)
        teams = await team_svc.get_user_teams(user)

        if not teams:
            await message.answer(
                "У тебя пока нет команд 🤷\n\n"
                "Создай свою или присоединись по ссылке!\n\n"
                "/newteam — создать команду",
            )
            return

        keyboard = team_inline_keyboard(teams)
        await message.answer(
            breadcrumb("Команда") + "Твои команды:",
            reply_markup=keyboard,
        )


@router.message(F.text == "➕ Создать команду")
async def new_team_start(message: Message, state: FSMContext):
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

    await message.answer("Как назовём команду? 🏷")
    await state.set_state(TeamCreateStates.name)


@router.message(TeamCreateStates.name)
async def new_team_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 100:
        await message.answer("Название должно быть от 2 до 100 символов 🤔")
        return

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        team_svc = TeamService(session)
        team = await team_svc.create_team(name, user)

        bot_username = (await message.bot.get_me()).username
        invite_link = f"https://t.me/{bot_username}?start=join_{team.slug}"

        await message.answer(
            TEAM_CREATED.format(name=team.name, slug=team.slug)
            + f"\n\n🔗 Пригласи друзей:\n<code>{invite_link}</code>",
        )

    await state.clear()


@router.message(Command("newteam"))
async def new_team_command(message: Message, state: FSMContext):
    await new_team_start(message, state)


@router.message(Command("leaveteam"))
async def leave_team(message: Message):
    parts = message.text.strip().split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Используй: /leaveteam <slug команды>")
        return

    slug = parts[1].strip()

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

        team_svc = TeamService(session)
        team = await team_svc.get_team_by_slug(slug)

        if not team:
            await message.answer("Команда не найдена 🤷")
            return

        left = await team_svc.leave_team(team.id, user)
        if left:
            await message.answer(TEAM_LEFT.format(name=team.name))
        else:
            await message.answer("Ты не в этой команде")


@router.callback_query(F.data == "team:create")
async def team_create_callback(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Как назовём команду? 🏷")
    await state.set_state(TeamCreateStates.name)
    await callback.answer()


@router.callback_query(F.data.startswith("team:link:"))
async def edit_call_link_start(callback: CallbackQuery, state: FSMContext):
    """Start editing call link for a team."""
    team_id = int(callback.data.split(":")[2])

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)
        if not user:
            await callback.answer("Сначала пройди /start")
            return

        from sqlalchemy import select
        from app.models.team import TeamMember

        stmt = select(TeamMember.role).where(
            TeamMember.team_id == team_id,
            TeamMember.user_id == user.id,
        )
        result = await session.execute(stmt)
        role = result.scalar_one_or_none()
        if role not in ("owner", "admin"):
            await callback.answer("Только владелец или админ может менять ссылку 🔒")
            return

        team_repo = TeamRepository(session)
        team = await team_repo.get(team_id)
        current = team.call_link or "не задана"

    await state.update_data(team_id=team_id)
    await state.set_state(TeamEditStates.call_link)
    await callback.message.answer(
        f"📞 Текущая ссылка: {current}\n\n"
        "Отправь новую ссылку на созвон (или /clear чтобы убрать):"
    )
    await callback.answer()


@router.message(Command("clear"), TeamEditStates.call_link)
async def edit_call_link_clear(message: Message, state: FSMContext):
    data = await state.get_data()
    team_id = data.get("team_id")
    if not team_id:
        await state.clear()
        return

    async with async_session_factory() as session:
        team_repo = TeamRepository(session)
        team = await team_repo.get(team_id)
        if team:
            team.call_link = None
            await session.commit()

    await state.clear()
    await message.answer("✅ Ссылка на созвон удалена")


@router.message(TeamEditStates.call_link)
async def edit_call_link_save(message: Message, state: FSMContext):
    data = await state.get_data()
    team_id = data.get("team_id")
    if not team_id:
        await state.clear()
        return

    link = message.text.strip()
    if not link.startswith(("http://", "https://")):
        await message.answer("Ссылка должна начинаться с http:// или https://")
        return

    async with async_session_factory() as session:
        team_repo = TeamRepository(session)
        team = await team_repo.get(team_id)
        if team:
            team.call_link = link
            await session.commit()

    await state.clear()
    await message.answer(f"✅ Ссылка на созвон обновлена!\n\n📞 {link}")


@router.callback_query(F.data.startswith("team:"))
async def team_callback(callback: CallbackQuery):
    parts = callback.data.split(":")
    action = parts[1]

    try:
        team_id = int(action)
    except ValueError:
        await callback.answer("Ошибка")
        return

    async with async_session_factory() as session:
        from app.repositories.status import StatusRepository

        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)

        team_svc = TeamService(session)
        members = await team_svc.get_team_members(team_id)

        if not members:
            await callback.answer("Команда пуста")
            return

        status_repo = StatusRepository(session)
        member_data = []
        for member in members:
            status = await status_repo.get_current_status(member.id)
            member_data.append((member, status.status if status else None))

        team = await team_svc.team_repo.get(team_id)
        team_name = team.name if team else "Команда"
        team_slug = team.slug if team else ""

        # Check user's role in this team
        is_admin = False
        if user:
            from sqlalchemy import select
            from app.models.team import TeamMember

            stmt = select(TeamMember.role).where(
                TeamMember.team_id == team_id,
                TeamMember.user_id == user.id,
            )
            result = await session.execute(stmt)
            role = result.scalar_one_or_none()
            is_admin = role in ("owner", "admin")

        text = breadcrumb("Команда", team_name) + format_team_members(team_name, member_data)

        # Show current call link
        if team and team.call_link:
            text += f"\n\n📞 Созвон: {team.call_link}"

        keyboard = team_detail_keyboard(team_id, team_slug, is_admin=is_admin)
        await callback.message.edit_text(text, reply_markup=keyboard)

    await callback.answer()


@router.callback_query(F.data.startswith("invite:"))
async def invite_callback(callback: CallbackQuery):
    slug = callback.data.split(":")[1]
    bot_username = (await callback.bot.get_me()).username
    invite_link = f"https://t.me/{bot_username}?start=join_{slug}"
    await callback.message.answer(
        f"🔗 Пригласительная ссылка:\n\n<code>{invite_link}</code>\n\n"
        f"Отправь её друзьям — они автоматически присоединятся к команде!",
    )
    await callback.answer()


@router.message(Command("setlink"))
async def set_team_link(message: Message):
    """Set call link for a team. Usage: /setlink <slug> <url>"""
    parts = message.text.strip().split(maxsplit=2)
    if len(parts) < 3:
        await message.answer(
            "Используй: /setlink <slug> <ссылка>\n\n"
            "Пример: /setlink тройничек https://meet.google.com/xxx"
        )
        return

    slug = parts[1].strip()
    link = parts[2].strip()

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)
        if not user:
            await message.answer(NOT_REGISTERED)
            return

        team_repo = TeamRepository(session)
        team = await team_repo.get_by_slug(slug)
        if not team:
            await message.answer(f"Команда «{slug}» не найдена 🤷")
            return

        # Check if user is owner/admin of this team
        from app.models.team import TeamMember

        from sqlalchemy import select

        stmt = select(TeamMember).where(
            TeamMember.team_id == team.id,
            TeamMember.user_id == user.id,
            TeamMember.role.in_(["owner", "admin"]),
        )
        result = await session.execute(stmt)
        if not result.scalar_one_or_none():
            await message.answer("Только владелец или админ может менять ссылку 🔒")
            return

        team.call_link = link
        await session.commit()

    await message.answer(f"✅ Ссылка для «{team.name}» обновлена!")
