from pydantic import BaseModel, ConfigDict


class SceneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    video_id: int
    order: int
    narration_text: str
    visual_prompt: str
    duration_seconds: float | None


class SceneUpdate(BaseModel):
    """Edição manual de uma cena antes de approve-script — depois disso, a
    narração e o visual já foram gerados a partir do texto daquele momento,
    editar não teria mais efeito (ver approve_video_script em routes/videos.py)."""

    narration_text: str | None = None
    visual_prompt: str | None = None
