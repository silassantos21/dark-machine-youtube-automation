from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import CopyrightRisk, VideoStatus, pg_enum


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(primary_key=True)
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"))

    # Tema fornecido pelo usuário (ex: "a casa abandonada na rua Ipiranga") —
    # ponto de partida de todo o resto do vídeo, substitui a identidade fixa
    # de canal que o modo Lo-Fi usava.
    theme: Mapped[str | None] = mapped_column(Text, nullable=True)
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[VideoStatus] = mapped_column(pg_enum(VideoStatus), default=VideoStatus.PENDING)

    # Roteiro completo gerado pelo ScriptWriterAgent (texto corrido, markdown) —
    # as cenas em si (narração + visual por bloco) vivem em Scene, não aqui.
    script: Mapped[str | None] = mapped_column(Text, nullable=True)

    thumbnail_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Nome de arquivo local (ver comentário equivalente em Scene) — só o vídeo
    # final (storage_url) sobe pro R2 hoje.
    thumbnail_filename: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Trilha de fundo — opcional, gerada via MusicGen quando preenchido.
    # None: sem trilha de fundo. "" (string vazia): o usuário quer trilha mas
    # deixa o ScriptWriterAgent sugerir o estilo certo pro nicho detectado no
    # tema (ver suggested_music_prompt em agents/script_writer.py — não existe
    # mais um estilo fixo de canal, cada vídeo pode ter um nicho diferente).
    # Qualquer outro valor: prompt explícito do usuário, nunca sobrescrito.
    music_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    replicate_prediction_id: Mapped[str | None] = mapped_column(String(120), nullable=True)

    storage_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    youtube_video_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    copyright_risk: Mapped[CopyrightRisk | None] = mapped_column(pg_enum(CopyrightRisk), nullable=True)
    copyright_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    channel: Mapped["Channel"] = relationship(back_populates="videos")
    tasks: Mapped[list["TaskRecord"]] = relationship(back_populates="video")
    metrics: Mapped[list["Metric"]] = relationship(back_populates="video")
    scenes: Mapped[list["Scene"]] = relationship(back_populates="video", order_by="Scene.order")
