import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import SYNC_VOTE_LABELS, SyncProposalStatus, SyncVoteOption
from app.models.sync import SyncProposal
from app.repositories.sync import SyncProposalRepository, SyncVoteRepository
from app.repositories.team import TeamRepository

logger = logging.getLogger(__name__)

PROPOSAL_TTL = timedelta(minutes=15)


def _vote_label(option: SyncVoteOption | str) -> str:
    return SYNC_VOTE_LABELS.get(option, str(option))


class SyncVotingService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.proposal_repo = SyncProposalRepository(session)
        self.vote_repo = SyncVoteRepository(session)
        self.team_repo = TeamRepository(session)

    async def create_proposal(self, team_id: int, proposed_by: int) -> SyncProposal:
        # Cancel any existing active proposal for this team + delete old votes
        existing = await self.proposal_repo.get_active_for_team(team_id)
        if existing:
            await self.vote_repo.delete_votes_for_proposal(existing.id)
            await self.proposal_repo.cancel_proposal(existing.id)

        proposal = await self.proposal_repo.create_proposal(team_id, proposed_by)
        await self.session.commit()
        await self.session.refresh(proposal)
        return proposal

    async def cast_vote(
        self, proposal_id: int, user_id: int, vote: SyncVoteOption
    ) -> dict:
        """Cast a vote and check for consensus. Returns result dict."""
        proposal = await self.proposal_repo.get(proposal_id)
        if not proposal:
            return {"status": "error", "message": "Предложение не найдено"}

        if proposal.status != SyncProposalStatus.PENDING:
            return {"status": "error", "message": "Голосование уже завершено"}

        # Check TTL
        try:
            ca = proposal.created_at
            if isinstance(ca, datetime):
                if ca.tzinfo is None:
                    ca = ca.replace(tzinfo=timezone.utc)
                if datetime.now(timezone.utc) - ca > PROPOSAL_TTL:
                    await self.proposal_repo.cancel_proposal(proposal_id)
                    await self.session.commit()
                    return {"status": "expired"}
        except Exception:
            logger.warning("TTL check failed", exc_info=True)

        # Cast the vote
        await self.vote_repo.cast_vote(proposal_id, user_id, vote)

        # If "not_today" — cancel immediately
        if vote == SyncVoteOption.NOT_TODAY:
            await self.proposal_repo.cancel_proposal(proposal_id)
            await self.session.commit()
            return {"status": "cancelled"}

        # Check consensus
        members = await self.team_repo.get_team_members(proposal.team_id)
        member_ids = {m.id for m in members}
        votes = await self.vote_repo.get_votes_for_proposal(proposal_id)

        voted_ids = {v.user_id for v in votes}
        # Only count votes from actual team members
        voted_member_ids = voted_ids & member_ids

        if voted_member_ids != member_ids:
            # Not everyone has voted yet
            await self.session.commit()
            return {
                "status": "pending",
                "voted": len(voted_member_ids),
                "total": len(member_ids),
            }

        # Everyone voted — check if all agree
        vote_options = {v.vote for v in votes if v.user_id in member_ids}

        if len(vote_options) == 1:
            # Consensus! All voted for the same option
            await self.proposal_repo.complete_proposal(proposal_id)
            await self.session.commit()
            return {
                "status": "consensus",
                "vote_option": vote_options.pop(),
                "team_id": proposal.team_id,
            }

        # Different votes — no consensus
        await self.proposal_repo.cancel_proposal(proposal_id)
        await self.session.commit()

        # Build vote summary: user_name → vote_label
        user_map = {m.id: m.first_name or m.username or "Аноним" for m in members}
        vote_summary = []
        for v in votes:
            if v.user_id in member_ids:
                vote_summary.append(
                    {"name": user_map.get(v.user_id, "?"), "vote": _vote_label(v.vote)}
                )
        return {"status": "no_consensus", "votes": vote_summary}

    async def get_proposal_status(self, proposal_id: int) -> dict | None:
        """Get current status of a proposal."""
        proposal = await self.proposal_repo.get(proposal_id)
        if not proposal:
            return None

        votes = await self.vote_repo.get_votes_for_proposal(proposal_id)
        members = await self.team_repo.get_team_members(proposal.team_id)
        member_ids = {m.id for m in members}

        voted_member_ids = {v.user_id for v in votes if v.user_id in member_ids}

        return {
            "status": proposal.status,
            "voted": len(voted_member_ids),
            "total": len(member_ids),
            "votes": {v.user_id: v.vote for v in votes},
        }
