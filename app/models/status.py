import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, intpk
from app.models.enums import UserStatusEnum


class UserStatus(Base):
    __tablename__ = "user_statuses"
    __table_args__ = (
        Index("idx_user_statuses_active", "user_id", "set_at"),
    )

    id: Mapped[intpk]
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[UserStatusEnum] = mapped_column(String(20), nullable=False)
    set_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    expires_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(Text)

    user: Mapped["User"] = relationship("User", back_populates="statuses")  # noqa: F821
