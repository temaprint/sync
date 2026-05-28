import datetime

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, created_at, intpk
from app.models.enums import SyncProposalStatus, SyncVoteOption


class SyncProposal(Base):
    __tablename__ = "sync_proposals"

    id: Mapped[intpk]
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id", ondelete="CASCADE"))
    proposed_by: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    status: Mapped[SyncProposalStatus] = mapped_column(
        String(20), default=SyncProposalStatus.PENDING
    )
    created_at: Mapped[datetime.datetime] = created_at

    votes: Mapped[list["SyncVote"]] = relationship(
        "SyncVote", back_populates="proposal", lazy="selectin"
    )


class SyncVote(Base):
    __tablename__ = "sync_votes"
    __table_args__ = (UniqueConstraint("proposal_id", "user_id"),)

    proposal_id: Mapped[int] = mapped_column(
        ForeignKey("sync_proposals.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    vote: Mapped[SyncVoteOption] = mapped_column(String(20))
    voted_at: Mapped[datetime.datetime] = created_at

    proposal: Mapped["SyncProposal"] = relationship("SyncProposal", back_populates="votes")
