from aiogram import F, Router
from aiogram.types import CallbackQuery

from app.bot.keyboards.inline import team_inline_keyboard
from app.bot.templates.messages import HOME_MENU
from app.db.session import async_session_factory
from app.services.team_service import TeamService
from app.services.user_service import UserService

router = Router()


@router.callback_query(F.data == "nav:home")
async def go_home(callback: CallbackQuery):
    await callback.message.edit_text(HOME_MENU)
    await callback.answer()


@router.callback_query(F.data == "nav:teams")
async def go_team_list(callback: CallbackQuery):
    """Back to team list from team detail."""
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)
        if not user:
            await callback.answer("Сначала пройди /start")
            return

        team_svc = TeamService(session)
        teams = await team_svc.get_user_teams(user)

    if not teams:
        await callback.message.edit_text(
            "У тебя пока нет команд 🤷\n\n"
            "Создай свою или присоединись по ссылке!\n\n"
            "/newteam — создать команду"
        )
    else:
        keyboard = team_inline_keyboard(teams)
        await callback.message.edit_text(
            "🏠 > Команда\n\nТвои команды:",
            reply_markup=keyboard,
        )
    await callback.answer()
