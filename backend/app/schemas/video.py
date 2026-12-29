from pydantic import BaseModel, ConfigDict


class VideoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    channel_id: int
    status: str
    theme: str | None
    title: str | None
    description: str | None
    script: str | None
    thumbnail_prompt: str | None
    music_prompt: str | None
    storage_url: str | None
    copyright_risk: str | None
    copyright_notes: str | None


class VideoUpdate(BaseModel):
    """Edição manual antes de approve-script (ver approve_video_script em
    routes/videos.py) — title/thumbnail_prompt/music_prompt já gerados pelo
    roteiro, mas ainda não consumidos pelas próximas etapas. `script` em si
    não é editável aqui: ele é só o registro em texto corrido do roteiro,
    quem alimenta a pipeline são as Scene (ver SceneUpdate)."""

    title: str | None = None
    thumbnail_prompt: str | None = None
    music_prompt: str | None = None
