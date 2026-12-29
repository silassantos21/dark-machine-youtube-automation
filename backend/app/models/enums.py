import enum

from sqlalchemy import Enum as SAEnum


def pg_enum(enum_cls: type[enum.Enum]) -> SAEnum:
    """Enum do SQLAlchemy configurado pra gravar o .value (ex: "pending"), não o
    .name (ex: "PENDING") — sem isso ele manda o nome do membro Python por
    padrão, que não bate com os valores criados no tipo enum do Postgres."""
    return SAEnum(enum_cls, values_callable=lambda obj: [e.value for e in obj])


class VideoStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATING_SCRIPT = "generating_script"
    # Pipeline pausada de propósito depois do roteiro — só avança quando o
    # endpoint approve_script (ver api/routes/videos.py) for chamado. Sem essa
    # pausa, as etapas pagas (TTS, FLUX, MusicGen) rodariam sobre um roteiro
    # que ninguém revisou ainda.
    AWAITING_SCRIPT_APPROVAL = "awaiting_script_approval"
    GENERATING_VISUALS = "generating_visuals"
    GENERATING_NARRATION = "generating_narration"
    ASSEMBLING = "assembling"
    GENERATING_THUMBNAIL = "generating_thumbnail"
    UPLOADING = "uploading"
    PUBLISHED = "published"
    FAILED = "failed"


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    RETRYING = "retrying"


class CopyrightRisk(str, enum.Enum):
    BAIXO = "baixo"
    MEDIO = "medio"
    ALTO = "alto"
