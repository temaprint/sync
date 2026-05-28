import datetime

from sqlalchemy import Boolean, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import (
    ActiveDaysEnum,
    ActiveTimeEnum,
    FocusAreaEnum,
    WorkStyleEnum,
)


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    active_time: Mapped[ActiveTimeEnum | None] = mapped_column(String(20))
    active_days: Mapped[ActiveDaysEnum | None] = mapped_column(String(20))
    focus_area: Mapped[FocusAreaEnum | None] = mapped_column(String(50))
    work_style: Mapped[WorkStyleEnum | None] = mapped_column(String(50))
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False)
    bio: Mapped[str | None] = mapped_column(Text)

    user: Mapped["User"] = relationship("User", back_populates="profile")  # noqa: F821
