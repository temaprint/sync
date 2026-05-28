from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import SyncProposalStatus, SyncVoteOption
from app.models.sync import SyncProposal, SyncVote
from app.repositories.base import BaseRepository


class SyncProposalRepository(BaseRepository[SyncProposal]):
    def __init__(self, session: AsyncSession):
        super().__init__(SyncProposal, session)

    async def create_proposal(self, team_id: int, proposed_by: int) -> SyncProposal:
        return await self.create(team_id=team_id, proposed_by=proposed_by)

    async def get_active_for_team(self, team_id: int) -> SyncProposal | None:
        stmt = select(SyncProposal).where(
            SyncProposal.team_id == team_id,
            SyncProposal.status == SyncProposalStatus.PENDING,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def cancel_proposal(self, proposal_id: int) -> None:
        proposal = await self.get(proposal_id)
        if proposal:
            proposal.status = SyncProposalStatus.CANCELLED
            await self.session.flush()

    async def complete_proposal(self, proposal_id: int) -> None:
        proposal = await self.get(proposal_id)
        if proposal:
            proposal.status = SyncProposalStatus.COMPLETED
            await self.session.flush()


class SyncVoteRepository(BaseRepository[SyncVote]):
    def __init__(self, session: AsyncSession):
        super().__init__(SyncVote, session)

    async def cast_vote(
        self, proposal_id: int, user_id: int, vote: SyncVoteOption
    ) -> SyncVote:
        existing = await self.get_vote(proposal_id, user_id)
        if existing:
            existing.vote = vote
            await self.session.flush()
            return existing
        return await self.create(proposal_id=proposal_id, user_id=user_id, vote=vote)

    async def get_vote(self, proposal_id: int, user_id: int) -> SyncVote | None:
        stmt = select(SyncVote).where(
            SyncVote.proposal_id == proposal_id, SyncVote.user_id == user_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_votes_for_proposal(self, proposal_id: int) -> list[SyncVote]:
        stmt = select(SyncVote).where(SyncVote.proposal_id == proposal_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def delete_votes_for_proposal(self, proposal_id: int) -> None:
        from sqlalchemy import delete

        stmt = delete(SyncVote).where(SyncVote.proposal_id == proposal_id)
        await self.session.execute(stmt)
        await self.session.flush()
