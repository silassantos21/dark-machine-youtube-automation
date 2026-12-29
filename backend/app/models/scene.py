from sqlalchemy import Float, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Scene(Base):
    """Um bloco narrativo do roteiro — narração + referência visual próprias.

    Substitui o antigo par único music_prompt/visual_prompt em nível de vídeo:
    no modo "dark" a unidade de geração é a cena (texto narrado + imagem), não
    um loop ambiente único repetido por horas.
    """

    __tablename__ = "scenes"

    id: Mapped[int] = mapped_column(primary_key=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id"))

    order: Mapped[int] = mapped_column(Integer)
    narration_text: Mapped[str] = mapped_column(Text)
    visual_prompt: Mapped[str] = mapped_column(Text)

    # Calculada a partir da duração real do áudio de narração gerado — não é
    # um valor alvo definido de antemão, como era duration_seconds em Video.
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Nomes de arquivo dentro do storage_dir local do vídeo (ver
    # _video_storage_dir em tasks/pipeline.py) — assim como hoje, só o vídeo
    # final é enviado ao R2; esses intermediários nunca saem do disco local.
    image_filename: Mapped[str | None] = mapped_column(Text, nullable=True)
    audio_filename: Mapped[str | None] = mapped_column(Text, nullable=True)
    clip_filename: Mapped[str | None] = mapped_column(Text, nullable=True)

    video: Mapped["Video"] = relationship(back_populates="scenes")
