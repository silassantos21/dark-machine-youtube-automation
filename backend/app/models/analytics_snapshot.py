from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AnalyticsSnapshot(Base):
    """Consolidado diário do canal, incluindo o relatório gerado pelo AnalyticsInsightAgent."""

    __tablename__ = "analytics_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"))

    snapshot_date: Mapped[date] = mapped_column(Date)
    total_views: Mapped[int] = mapped_column(Integer, default=0)
    total_watch_time_hours: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    subscribers: Mapped[int] = mapped_column(Integer, default=0)
    estimated_revenue_usd: Mapped[float] = mapped_column(Numeric(10, 2), default=0)

    # Relatório em português gerado pelo AnalyticsInsightAgent (insights + ações prioritárias).
    ai_report: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    channel: Mapped["Channel"] = relationship(back_populates="analytics_snapshots")
