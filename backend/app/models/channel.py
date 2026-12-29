from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Channel(Base):
    __tablename__ = "channels"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    youtube_channel_id: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)

    # E-mail da conta Google que autorizou via OAuth — é o que temos disponível
    # no momento do login, antes de qualquer chamada à YouTube Data API para
    # descobrir o youtube_channel_id de fato.
    google_account_email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)

    # Refresh token do OAuth2 do Google associado à conta dona do canal.
    # TODO: criptografar em repouso antes de qualquer deploy multi-usuário.
    google_refresh_token: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Preferências de geração: subgênero, faixa de BPM, tema visual, etc.
    style_preferences: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    uploads_per_day: Mapped[int] = mapped_column(default=2)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    videos: Mapped[list["Video"]] = relationship(back_populates="channel")
    analytics_snapshots: Mapped[list["AnalyticsSnapshot"]] = relationship(back_populates="channel")
