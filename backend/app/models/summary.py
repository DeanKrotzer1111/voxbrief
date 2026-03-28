"""Summary model for AI-generated meeting summaries."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.core.database import Base


class Summary(Base):
    __tablename__ = "summaries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    meeting_id: Mapped[int] = mapped_column(
        ForeignKey("meetings.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    executive_summary: Mapped[str] = mapped_column(Text, nullable=False)
    key_points: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    topics_discussed: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    sentiment: Mapped[str | None] = mapped_column(String(32), nullable=True)
    model_used: Mapped[str] = mapped_column(String(64), default="gpt-4o")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    meeting: Mapped["Meeting"] = relationship(back_populates="summary")  # noqa: F821

    def __repr__(self) -> str:
        return f"<Summary id={self.id} meeting_id={self.meeting_id}>"
