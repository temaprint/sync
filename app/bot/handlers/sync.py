from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.inline import (
    sync_strangers_keyboard,
    sync_target_keyboard,
    sync_team_select_keyboard,
    sync_vote_keyboard,
)
from app.bot.templates.messages import (
    NOT_REGISTERED,
    SYNC_ALREADY_ACTIVE,
    SYNC_CANCELLED_NO_CONSENSUS,
    SYNC_CANCELLED_NOT_TODAY,
    SYNC_CHOOSE_TARGET,
    SYNC_CONSENSUS,
    SYNC_NO_CALL_LINK,
    SYNC_NO_STRANGERS,
    SYNC_PROPOSAL_EXPIRED,
    SYNC_VOTE_REQUEST,
    SYNC_WAITING_VOTES,
    breadcrumb,
)
from app.db.session import async_session_factory
from app.models.enums import SyncVoteOption, SYNC_VOTE_LABELS
from app.repositories.team import TeamRepository
from app.services.sync_voting import SyncVotingService
from app.services.user_service import UserService

router = Router()


def _vote_label(option: SyncVoteOption) -> str:
    return SYNC_VOTE_LABELS.get(option, str(option))


@router.message(F.text == "🔄 Sync")
async def sync_menu(message: Message):
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(message.from_user.id)

        if not user or not user.profile or not user.profile.onboarding_completed:
            await message.answer(NOT_REGISTERED)
            return

    await message.answer(
        breadcrumb("Sync") + SYNC_CHOOSE_TARGET,
        reply_markup=sync_target_keyboard(),
    )


@router.callback_query(F.data == "sync:back")
async def sync_back(callback: CallbackQuery):
    """Back to sync target selection."""
    try:
        await callback.message.edit_text(
            breadcrumb("Sync") + SYNC_CHOOSE_TARGET,
            reply_markup=sync_target_keyboard(),
        )
    except TelegramBadRequest:
        pass
    await callback.answer()


@router.callback_query(F.data == "sync:team")
async def sync_choose_team(callback: CallbackQuery):
    """Show user's teams for sync."""
    async with async_session_factory() as session:
        from app.services.team_service import TeamService

        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)
        if not user:
            await callback.answer("Сначала пройди /start")
            return

        team_svc = TeamService(session)
        teams = await team_svc.get_user_teams(user)

    if not teams:
        await callback.message.edit_text(
            breadcrumb("Sync", "Команда") + "У тебя пока нет команд 🤷\n\n"
            "Создай команду через /newteam и пригласи друзей!",
        )
        await callback.answer()
        return

    await callback.message.edit_text(
        breadcrumb("Sync", "Команда") + "Выбери команду для синка:",
        reply_markup=sync_team_select_keyboard(teams),
    )
    await callback.answer()


@router.callback_query(F.data == "sync:strangers")
async def sync_strangers(callback: CallbackQuery):
    """Show online strangers."""
    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)
        if not user:
            await callback.answer("Сначала пройди /start")
            return

        # Get user's team member IDs
        team_repo = TeamRepository(session)
        user_teams = await team_repo.get_user_teams(user.id)
        team_member_ids = set()
        for team in user_teams:
            members = await team_repo.get_team_members(team.id)
            team_member_ids.update(m.id for m in members)

        # Get online users
        online_grinding = await svc.get_online_users("grinding")
        online_chilling = await svc.get_online_users("chilling")
        online = online_grinding + online_chilling

        # Filter out self and team members
        strangers = [u for u in online if u.id != user.id and u.id not in team_member_ids]

    if not strangers:
        try:
            await callback.message.edit_text(
                breadcrumb("Sync", "Незнакомцы") + SYNC_NO_STRANGERS,
            )
        except TelegramBadRequest:
            pass
        await callback.answer()
        return

    await callback.message.edit_text(
        breadcrumb("Sync", "Незнакомцы") + "Онлайн-народ вне твоих команд:\n\n"
        "Нажми на имя, чтобы написать:",
        reply_markup=sync_strangers_keyboard(strangers),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("sync:msg:"))
async def sync_message_stranger(callback: CallbackQuery):
    """Open DM-like prompt for stranger."""
    target_id = int(callback.data.split(":")[2])
    async with async_session_factory() as session:
        svc = UserService(session)
        target = await svc.user_repo.get(target_id)

    if not target or not target.username:
        await callback.answer("Пользователь не найден")
        return

    name = target.first_name or target.username
    await callback.message.edit_text(
        f"💬 Напиши <a href=\"https://t.me/{target.username}\">{name}</a> "
        f"в личку — предложи синкнуться!"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("sync:start:"))
async def sync_start_team(callback: CallbackQuery):
    """Start sync proposal for a team."""
    team_id = int(callback.data.split(":")[2])

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)
        if not user:
            await callback.answer("Сначала пройди /start")
            return

        sync_svc = SyncVotingService(session)

        # Cancel existing active proposal if any, then create fresh
        proposal = await sync_svc.create_proposal(team_id, user.id)

        # Get team members
        team_repo = TeamRepository(session)
        members = await team_repo.get_team_members(team_id)
        team = await team_repo.get(team_id)

        proposer_name = user.first_name or user.username or "Аноним"

    # Send vote request to ALL members (including proposer)
    bot = callback.bot
    reachable = []
    unreachable = []
    for member in members:
        vote_text = SYNC_VOTE_REQUEST.format(proposer=proposer_name)
        try:
            await bot.send_message(
                chat_id=member.telegram_id,
                text=vote_text,
                reply_markup=sync_vote_keyboard(proposal.id),
            )
            reachable.append(member)
        except Exception:
            unreachable.append(member)

    # Confirm to proposer
    total = len(reachable)
    extra = ""
    if unreachable:
        names = ", ".join(m.first_name or m.username or "?" for m in unreachable)
        extra = f"\n\n⚠️ Не удалось доставить: {names}\nГолосование среди {total} доступных."

    try:
        await callback.message.edit_text(
            breadcrumb("Sync", "Команда")
            + SYNC_WAITING_VOTES.format(voted=1, total=total)
            + extra,
        )
    except TelegramBadRequest:
        pass
    await callback.answer()


@router.callback_query(F.data.startswith("sync:vote:"))
async def sync_vote(callback: CallbackQuery):
    """Handle a sync vote."""
    parts = callback.data.split(":")
    proposal_id = int(parts[2])
    vote_option = SyncVoteOption(parts[3])

    async with async_session_factory() as session:
        svc = UserService(session)
        user = await svc.get_user(callback.from_user.id)
        if not user:
            await callback.answer("Сначала пройди /start")
            return

        sync_svc = SyncVotingService(session)
        result = await sync_svc.cast_vote(proposal_id, user.id, vote_option)

    if result["status"] == "error":
        await callback.answer(result["message"], show_alert=True)
        return

    if result["status"] == "cancelled":
        # Someone voted "not today" — notify all team members
        await _notify_team_cancelled(callback.bot, proposal_id, "not_today")
        await callback.answer("❌ Синк отменён — кто-то ответил «Не сегодня»")
        return

    if result["status"] == "expired":
        await callback.answer(SYNC_PROPOSAL_EXPIRED, show_alert=True)
        return

    if result["status"] == "pending":
        await callback.answer(
            f"✅ Голос принят! Ждём остальных ({result['voted']}/{result['total']})"
        )
        return

    if result["status"] == "consensus":
        # All agreed — send call link
        await _notify_team_consensus(callback.bot, proposal_id, result["vote_option"])
        await callback.answer("🎉 Все согласны! Ссылка на созвон отправлена.")
        return

    if result["status"] == "no_consensus":
        # Different votes — cancel, show who voted what
        await _notify_team_no_consensus(callback.bot, proposal_id, result.get("votes", []))
        await callback.answer("❌ Консенсус не достигнут — выбрали разное время")
        return


async def _get_team_member_ids(proposal_id: int) -> tuple[list[int], int]:
    """Get telegram IDs for all team members and team_id."""
    async with async_session_factory() as session:
        from app.repositories.sync import SyncProposalRepository

        proposal_repo = SyncProposalRepository(session)
        proposal = await proposal_repo.get(proposal_id)
        if not proposal:
            return [], 0

        team_repo = TeamRepository(session)
        members = await team_repo.get_team_members(proposal.team_id)
        team = await team_repo.get(proposal.team_id)
        telegram_ids = [m.telegram_id for m in members]
        return telegram_ids, proposal.team_id


async def _notify_team_cancelled(bot, proposal_id: int, reason: str):
    """Notify all team members that sync was cancelled."""
    telegram_ids, _ = await _get_team_member_ids(proposal_id)

    if reason == "not_today":
        text = SYNC_CANCELLED_NOT_TODAY
    else:
        text = SYNC_CANCELLED_NO_CONSENSUS

    for tid in telegram_ids:
        try:
            await bot.send_message(chat_id=tid, text=text)
        except Exception:
            pass


async def _notify_team_no_consensus(bot, proposal_id: int, votes_summary: list[dict]):
    """Notify all team members that consensus was not reached, show votes."""
    telegram_ids, _ = await _get_team_member_ids(proposal_id)

    lines = ["❌ <b>Консенсус не достигнут</b>\n", "Голоса:"]
    for v in votes_summary:
        lines.append(f"  {v['name']}: {v['vote']}")

    lines.append("\nПопробуйте ещё раз — /sync")
    text = "\n".join(lines)

    for tid in telegram_ids:
        try:
            await bot.send_message(chat_id=tid, text=text)
        except Exception:
            pass


async def _notify_team_consensus(bot, proposal_id: int, vote_option: SyncVoteOption):
    """Notify all team members that consensus was reached."""
    async with async_session_factory() as session:
        from app.repositories.sync import SyncProposalRepository

        proposal_repo = SyncProposalRepository(session)
        proposal = await proposal_repo.get(proposal_id)
        if not proposal:
            return

        team_repo = TeamRepository(session)
        members = await team_repo.get_team_members(proposal.team_id)
        team = await team_repo.get(proposal.team_id)

    call_link = team.call_link if team else None
    option_label = _vote_label(vote_option)

    if call_link:
        text = SYNC_CONSENSUS.format(option=option_label, call_link=call_link)
    else:
        text = SYNC_CONSENSUS.format(option=option_label, call_link="") + "\n\n" + SYNC_NO_CALL_LINK

    for member in members:
        try:
            await bot.send_message(chat_id=member.telegram_id, text=text)
        except Exception:
            pass
