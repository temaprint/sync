import datetime

from sqlalchemy import BigInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, created_at, intpk, updated_at


class User(Base):
    __tablename__ = "users"

    id: Mapped[intpk]
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(255))
    first_name: Mapped[str | None] = mapped_column(String(255))
    last_name: Mapped[str | None] = mapped_column(String(255))
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")
    created_at: Mapped[datetime.datetime] = created_at
    updated_at: Mapped[datetime.datetime] = updated_at

    profile: Mapped["UserProfile | None"] = relationship(
        "UserProfile", back_populates="user", uselist=False, lazy="selectin"
    )
    statuses: Mapped[list["UserStatus"]] = relationship(
        "UserStatus", back_populates="user", lazy="selectin"
    )
    teams: Mapped[list["TeamMember"]] = relationship(
        "TeamMember", back_populates="user", lazy="selectin"
    )


from app.models.profile import UserProfile  # noqa: E402
from app.models.status import UserStatus  # noqa: E402
from app.models.team import TeamMember  # noqa: E402
