from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import verify_internal_api_key
from app.db.session import get_db
from app.models.channel import Channel
from app.models.enums import VideoStatus
from app.models.scene import Scene
from app.models.video import Video
from app.schemas.scene import SceneOut, SceneUpdate
from app.schemas.video import VideoOut, VideoUpdate
from app.tasks.pipeline import approve_script, start_production_pipeline


def _require_awaiting_approval(video: Video) -> None:
    """Edição manual do roteiro/cenas só é permitida enquanto a pipeline está
    parada esperando aprovação — depois disso as próximas etapas já
    consumiram (ou estão consumindo) o texto antigo, editar não teria efeito
    e só confundiria o que de fato foi gerado."""
    if video.status != VideoStatus.AWAITING_SCRIPT_APPROVAL:
        raise HTTPException(
            status_code=409,
            detail=f"Video is in status '{video.status.value}', not awaiting script approval",
        )

router = APIRouter(prefix="/videos", tags=["videos"])


@router.post("/produce", dependencies=[Depends(verify_internal_api_key)])
def produce_video(
    channel_id: int, theme: str, music_prompt: str | None = None, db: Session = Depends(get_db)
) -> dict:
    """Dispara só a etapa de roteiro para um canal, a partir de um tema — a
    pipeline PARA em AWAITING_SCRIPT_APPROVAL (ver tasks/pipeline.py) até
    alguém ler o roteiro (GET /videos/{id}) e chamar POST /{id}/approve-script.
    As etapas pagas (TTS, FLUX, MusicGen) só rodam depois dessa aprovação.

    `music_prompt`: omitido/None = sem trilha de fundo, só a narração. ""
    (string vazia) = quer trilha, mas deixa o ScriptWriterAgent escolher o
    estilo certo pro nicho detectado no tema. Qualquer outro valor = prompt
    próprio, usado como está (ver models/video.py e tasks/pipeline.py).

    Endpoint de conveniência para testar a pipeline localmente antes do Sprint 3
    ter uma fila de produção de verdade no dashboard.
    """
    channel = db.get(Channel, channel_id)
    if channel is None:
        raise HTTPException(status_code=404, detail="Channel not found")

    video_id = start_production_pipeline(channel_id, theme=theme, music_prompt=music_prompt)
    return {"video_id": video_id}


@router.post("/{video_id}/approve-script", dependencies=[Depends(verify_internal_api_key)])
def approve_video_script(video_id: int, db: Session = Depends(get_db)) -> dict:
    """Libera o restante da pipeline depois que o roteiro (GET /videos/{id})
    foi revisado. Só funciona se o vídeo estiver parado esperando essa
    aprovação — chamar de novo num vídeo que já passou daqui não faz nada
    duas vezes, nem reabre um vídeo que já falhou ou terminou."""
    video = db.get(Video, video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    _require_awaiting_approval(video)

    approve_script(video_id)
    return {"video_id": video_id}


@router.patch("/{video_id}", response_model=VideoOut, dependencies=[Depends(verify_internal_api_key)])
def update_video(video_id: int, payload: VideoUpdate, db: Session = Depends(get_db)) -> Video:
    """Corrige título/thumbnail_prompt/music_prompt antes de aprovar o roteiro
    — evita ter que rejeitar o vídeo inteiro (e gastar de novo no Claude) só
    por um ajuste pequeno. Só os campos enviados no corpo são alterados."""
    video = db.get(Video, video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    _require_awaiting_approval(video)

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(video, field, value)
    db.commit()
    db.refresh(video)
    return video


@router.patch(
    "/{video_id}/scenes/{scene_id}",
    response_model=SceneOut,
    dependencies=[Depends(verify_internal_api_key)],
)
def update_scene(video_id: int, scene_id: int, payload: SceneUpdate, db: Session = Depends(get_db)) -> Scene:
    """Corrige a narração ou o visual_prompt de uma cena específica antes de
    aprovar — o mesmo motivo do update_video: ajustar em vez de descartar o
    vídeo inteiro e gerar outro roteiro do zero."""
    video = db.get(Video, video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    _require_awaiting_approval(video)

    scene = db.get(Scene, scene_id)
    if scene is None or scene.video_id != video_id:
        raise HTTPException(status_code=404, detail="Scene not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(scene, field, value)
    db.commit()
    db.refresh(scene)
    return scene


@router.get("/{video_id}", response_model=VideoOut, dependencies=[Depends(verify_internal_api_key)])
def get_video(video_id: int, db: Session = Depends(get_db)) -> Video:
    video = db.get(Video, video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return video


@router.get(
    "/{video_id}/scenes", response_model=list[SceneOut], dependencies=[Depends(verify_internal_api_key)]
)
def list_scenes(video_id: int, db: Session = Depends(get_db)) -> list[Scene]:
    video = db.get(Video, video_id)
    if video is None:
        raise HTTPException(status_code=404, detail="Video not found")
    return db.query(Scene).filter(Scene.video_id == video_id).order_by(Scene.order).all()
