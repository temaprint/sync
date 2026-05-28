from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from app.bot.filters import AdminFilter
from app.bot.keyboards.inline import admin_menu_keyboard
from app.bot.templates.messages import breadcrumb
from app.db.session import async_session_factory
from app.services.admin_service import AdminService

router = Router()


@router.message(Command("admin"), AdminFilter())
async def admin_menu(message: Message):
    await message.answer(
        breadcrumb("Админка") + "🔧 <b>Админ-панель</b>\n\n"
        "/stats — общая статистика\n"
        "/users — последние пользователи\n"
        "/activity — активность по часам",
        reply_markup=admin_menu_keyboard(),
    )


@router.message(Command("stats"), AdminFilter())
async def admin_stats(message: Message):
    async with async_session_factory() as session:
        svc = AdminService(session)
        text = await svc.get_full_stats()
    await message.answer(text)


@router.message(Command("users"), AdminFilter())
async def admin_users(message: Message):
    async with async_session_factory() as session:
        svc = AdminService(session)
        text = await svc.format_recent_users()
    await message.answer(text)


@router.message(Command("activity"), AdminFilter())
async def admin_activity(message: Message):
    async with async_session_factory() as session:
        svc = AdminService(session)
        text = await svc.format_hourly_activity()
    await message.answer(text)


@router.callback_query(F.data.startswith("admin:"), AdminFilter())
async def admin_callback(callback: CallbackQuery):
    action = callback.data.split(":")[1]

    async with async_session_factory() as session:
        svc = AdminService(session)

        if action == "stats":
            text = await svc.get_full_stats()
        elif action == "users":
            text = await svc.format_recent_users()
        elif action == "activity":
            text = await svc.format_hourly_activity()
        else:
            await callback.answer("Неизвестное действие")
            return

    await callback.message.edit_text(text, reply_markup=admin_menu_keyboard())
    await callback.answer()


@router.message(Command("admin"))
async def admin_denied(message: Message):
    """Non-admin trying to access admin commands."""
    await message.answer("Это не для тебя 😉")
