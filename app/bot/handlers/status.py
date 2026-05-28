from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.inline import status_inline_keyboard
from app.bot.templates.messages import NOT_REGISTERED, STATUS_CHANGED, breadcrumb, status_changed_message
from app.db.session import async_session_factory
from app.models.enums import STATUS_EMOJI, STATUS_LABELS, UserStatusEnum
from app.services.notification_service import NotificationService
from app.services.sync_service import SyncService
from app.services.team_service import TeamService
from app.services.user_service import UserService

router = Router()


@router.message(F.text == "👀 Кто онлайн?")
async def who_online(message: Message):
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

        grinding = await svc.get_online_users("grinding")
        chilling = await svc.get_online_users("chilling")
        online = grinding + chilling

        if not online:
            await message.answer(breadcrumb("Онлайн") + "🤷 Никого нет онлайн")
            return

        lines = [breadcrumb("Онлайн")]

        if grinding:
            names = ", ".join(
                f"{STATUS_EMOJI[UserStatusEnum.GRINDING]} {u.first_name or u.username or 'Аноним'}"
                for u in grinding
                if u.id != user.id
            )
            if names:
                lines.append(f"⚡ Фигачат: {names}")

        if chilling:
            names = ", ".join(
                f"{STATUS_EMOJI[UserStatusEnum.CHILLING]} {u.first_name or u.username or 'Аноним'}"
                for u in chilling
                if u.id != user.id
            )
            if names:
                lines.append(f"🛋 Чиллят: {names}")

        total = len(online)
        lines.append(f"\n📊 Всего онлайн: {total}")

        await message.answer("\n".join(lines))


@router.message(F.text == "📊 Статус")
async def status_menu(message: Message):
    """Show status selector with current status highlighted."""
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

        current = await svc.get_current_status(user.id)
        current_status = current.status if current else None

        emoji = STATUS_EMOJI.get(current_status, "⚪")
        label = STATUS_LABELS.get(current_status, "Не выбран")

        await message.answer(
            breadcrumb("Статус") + f"Сейчас: {emoji} {label}",
            reply_markup=status_inline_keyboard(current_status),
        )


@router.callback_query(F.data.startswith("status:"))
async def status_from_callback(callback: CallbackQuery):
    status_str = callback.data.split(":")[1]
    try:
        status = UserStatusEnum(status_str)
    except ValueError:
        await callback.answer("Неизвестный статус")
        return

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await callback.answer("Сначала пройди /start")
            return

        await svc.set_status(user.id, status)

        # Notify team members about status change
        team_svc = TeamService(session)
        teams = await team_svc.get_user_teams(user)
        for team in teams:
            try:
                notif_svc = NotificationService(session, callback.bot)
                await notif_svc.notify_team_status_change(team.id, user.id, status)
            except Exception:
                pass  # Don't block status update on notification failure

        online_users = await svc.get_online_users(status.value)
        online_count = max(len(online_users) - 1, 0)

        sync_svc = SyncService(session)
        sync_msg = await sync_svc.format_sync_for_user(user)

        emoji = STATUS_EMOJI[status]
        label = STATUS_LABELS[status]
        text = f"{emoji} {label}"

        confirm = STATUS_CHANGED.get(status, "")
        if confirm:
            text = confirm

        if online_count > 0:
            text += f"\n\n{sync_msg}"

        try:
            await callback.message.edit_text(
                text,
                reply_markup=status_inline_keyboard(status),
            )
        except TelegramBadRequest:
            pass
