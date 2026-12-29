from datetime import datetime, timezone
from pathlib import Path

from celery import Task, chain

from app.agents.copyright_guard import review_video
from app.agents.script_writer import generate_script
from app.agents.seo_optimization import generate_seo_metadata
from app.agents.visual_director import direct_visuals
from app.core.celery_app import celery_app
from app.core.config import settings
from app.db.session import SessionLocal
from app.models.enums import CopyrightRisk, TaskStatus, VideoStatus
from app.models.scene import Scene
from app.models.task import TaskRecord
from app.models.video import Video
from app.services.media_probe import probe_duration
from app.services.music_generation import generate_music
from app.services.narration import generate_narration
from app.services.storage import upload_video
from app.services.thumbnail_generation import generate_thumbnail
from app.services.video_assembly import assemble_scene_clip, concat_scene_clips, mix_background_music
from app.services.visual_generation import generate_scene_visual


class PipelineTask(Task):
    """Garante que o vídeo não fique preso num status intermediário pra sempre.

    Cada task já loga a própria falha em TaskRecord, mas isso não é visível no
    Video em si — sem isso, esgotar as 3 tentativas de retry deixava o vídeo
    parado no status do estágio que falhou indefinidamente, silenciosamente,
    sem nenhum jeito de saber que a pipeline morreu ali.
    """

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        video_id = args[0] if args else kwargs.get("video_id")
        if video_id is None:
            return
        db = SessionLocal()
        try:
            video = db.get(Video, video_id)
            if video and video.status != VideoStatus.FAILED:
                video.status = VideoStatus.FAILED
                db.commit()
        finally:
            db.close()


def pipeline_task(func):
    """Aplica a config padrão de retry (3 tentativas, backoff exponencial) a uma task da pipeline."""
    return celery_app.task(
        base=PipelineTask,
        bind=True,
        autoretry_for=(Exception,),
        retry_backoff=True,
        retry_kwargs={"max_retries": 3},
    )(func)


def _video_storage_dir(video_id: int) -> Path:
    return Path(settings.storage_dir) / str(video_id)


def _log_task_start(db, video_id: int, task_type: str, celery_task_id: str | None) -> TaskRecord:
    record = TaskRecord(
        video_id=video_id,
        task_type=task_type,
        celery_task_id=celery_task_id,
        status=TaskStatus.RUNNING,
        started_at=datetime.now(timezone.utc),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def _log_task_end(db, record: TaskRecord, error: str | None = None) -> None:
    record.status = TaskStatus.FAILED if error else TaskStatus.SUCCESS
    record.finished_at = datetime.now(timezone.utc)
    record.error_message = error
    db.commit()


@pipeline_task
def generate_script_task(self, video_id: int) -> int:
    """Roteiro (ScriptWriterAgent) + refinamento visual/thumbnail (VisualDirectorAgent)
    — cria os registros de Scene na mesma task, já com o visual_prompt final."""
    db = SessionLocal()
    record = _log_task_start(db, video_id, "generate_script", self.request.id)
    try:
        video = db.get(Video, video_id)
        video.status = VideoStatus.GENERATING_SCRIPT
        db.commit()

        script_data = generate_script(video.theme)
        raw_prompts = [scene["visual_prompt"] for scene in script_data["scenes"]]
        visual_data = direct_visuals(video.theme, raw_prompts)

        video.title = script_data["title"]
        video.script = script_data["script"]
        video.thumbnail_prompt = visual_data["thumbnail_prompt"]
        # "" é o sinal de "quero trilha de fundo, mas escolha o estilo pelo
        # nicho" (ver comentário em models/video.py) — um music_prompt
        # explícito do usuário nunca é sobrescrito, e None continua sem trilha.
        if video.music_prompt == "":
            video.music_prompt = script_data["suggested_music_prompt"]
        db.commit()

        for order, (raw_scene, refined_prompt) in enumerate(
            zip(script_data["scenes"], visual_data["scene_visual_prompts"])
        ):
            db.add(
                Scene(
                    video_id=video_id,
                    order=order,
                    narration_text=raw_scene["narration_text"],
                    visual_prompt=refined_prompt,
                )
            )
        # Pausa aqui de propósito — as etapas seguintes custam dinheiro de
        # verdade (TTS, FLUX, MusicGen) e não devem rodar sobre um roteiro que
        # ainda não foi revisado. A chain continua só quando approve_script
        # (chamado via POST /videos/{id}/approve-script) disparar o restante.
        video.status = VideoStatus.AWAITING_SCRIPT_APPROVAL
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def generate_scene_narration_task(self, video_id: int) -> int:
    """Narração por cena via TTS — precisa rodar antes do visual de cada cena,
    já que a duração do clipe (Ken Burns) é definida pela duração do áudio."""
    db = SessionLocal()
    record = _log_task_start(db, video_id, "generate_scene_narration", self.request.id)
    try:
        video = db.get(Video, video_id)
        video.status = VideoStatus.GENERATING_NARRATION
        db.commit()

        storage_dir = _video_storage_dir(video_id)
        scenes = db.query(Scene).filter(Scene.video_id == video_id).order_by(Scene.order).all()
        for scene in scenes:
            audio_filename = f"scene_{scene.order}_audio.wav"
            generate_narration(storage_dir / audio_filename, scene.narration_text)
            scene.audio_filename = audio_filename
            scene.duration_seconds = probe_duration(storage_dir / audio_filename)
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def generate_scene_visuals_task(self, video_id: int) -> int:
    db = SessionLocal()
    record = _log_task_start(db, video_id, "generate_scene_visuals", self.request.id)
    try:
        video = db.get(Video, video_id)
        video.status = VideoStatus.GENERATING_VISUALS
        db.commit()

        storage_dir = _video_storage_dir(video_id)
        scenes = db.query(Scene).filter(Scene.video_id == video_id).order_by(Scene.order).all()
        for scene in scenes:
            narration_path = storage_dir / scene.audio_filename
            image_path, clip_path = generate_scene_visual(storage_dir, scene.visual_prompt, scene.order, narration_path)
            scene.image_filename = image_path.name
            scene.clip_filename = clip_path.name
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def generate_background_music_task(self, video_id: int) -> int:
    """Trilha de fundo é opcional — sem music_prompt no vídeo, essa task não
    faz nada (a chain continua, assemble_video_task detecta a ausência)."""
    db = SessionLocal()
    record = _log_task_start(db, video_id, "generate_background_music", self.request.id)
    try:
        video = db.get(Video, video_id)
        if video.music_prompt:
            storage_dir = _video_storage_dir(video_id)
            generate_music(storage_dir, video.music_prompt)

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def assemble_video_task(self, video_id: int) -> int:
    db = SessionLocal()
    record = _log_task_start(db, video_id, "assemble_video", self.request.id)
    try:
        video = db.get(Video, video_id)
        video.status = VideoStatus.ASSEMBLING
        db.commit()

        storage_dir = _video_storage_dir(video_id)
        scenes = db.query(Scene).filter(Scene.video_id == video_id).order_by(Scene.order).all()

        combined_paths = []
        for scene in scenes:
            combined_path = storage_dir / f"scene_{scene.order}_combined.mp4"
            assemble_scene_clip(
                storage_dir / scene.clip_filename,
                storage_dir / scene.audio_filename,
                combined_path,
            )
            combined_paths.append(combined_path)

        narrated_path = storage_dir / "narrated.mp4"
        concat_scene_clips(combined_paths, narrated_path)

        # generate_music() grava sempre em "audio.wav" dentro do storage_dir —
        # ver music_generation.py. Sua ausência é o sinal de que a trilha de
        # fundo opcional não foi pedida pra esse vídeo.
        music_path = storage_dir / "audio.wav"
        if music_path.exists():
            output_path = storage_dir / "final.mp4"
            mix_background_music(narrated_path, music_path, output_path)
        else:
            output_path = narrated_path

        r2_key = f"videos/{video_id}/final.mp4"
        upload_video(output_path, r2_key)
        # Key do objeto no R2, não uma URL pública — o bucket é privado.
        video.storage_url = r2_key
        video.duration_seconds = round(sum(scene.duration_seconds for scene in scenes))
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def generate_thumbnail_task(self, video_id: int) -> int:
    db = SessionLocal()
    record = _log_task_start(db, video_id, "generate_thumbnail", self.request.id)
    try:
        video = db.get(Video, video_id)
        video.status = VideoStatus.GENERATING_THUMBNAIL
        db.commit()

        thumbnail_path = generate_thumbnail(_video_storage_dir(video_id), video.thumbnail_prompt)
        video.thumbnail_filename = thumbnail_path.name
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def generate_seo_metadata_task(self, video_id: int) -> int:
    db = SessionLocal()
    record = _log_task_start(db, video_id, "seo_metadata", self.request.id)
    try:
        video = db.get(Video, video_id)
        metadata = generate_seo_metadata(video)
        video.title = metadata["title"]
        video.description = metadata["description"]
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


@pipeline_task
def copyright_check_task(self, video_id: int) -> int:
    db = SessionLocal()
    record = _log_task_start(db, video_id, "copyright_check", self.request.id)
    try:
        video = db.get(Video, video_id)
        recent_videos = (
            db.query(Video)
            .filter(Video.channel_id == video.channel_id, Video.id != video.id)
            .order_by(Video.created_at.desc())
            .limit(5)
            .all()
        )

        review = review_video(video, recent_videos)
        video.copyright_risk = CopyrightRisk(review["overall_risk"])
        video.copyright_notes = review["reasoning"]

        # Risco alto trava a pipeline pra revisão manual; upload real ainda não
        # está encadeado aqui de propósito — é o próximo passo, sob aprovação explícita.
        video.status = VideoStatus.FAILED if review["overall_risk"] == "alto" else VideoStatus.UPLOADING
        db.commit()

        _log_task_end(db, record)
        return video_id
    except Exception as exc:
        _log_task_end(db, record, error=str(exc))
        raise
    finally:
        db.close()


def start_production_pipeline(channel_id: int, theme: str, music_prompt: str | None = None) -> int:
    """Cria um Video pendente e dispara só a etapa de roteiro.

    A pipeline PARA depois disso, em AWAITING_SCRIPT_APPROVAL — as etapas
    seguintes (narração, visuais, trilha de fundo, montagem, thumbnail, SEO,
    copyright) custam dinheiro de verdade (TTS, FLUX, MusicGen) e só devem
    rodar depois que alguém ler o roteiro e chamar approve_script.

    `music_prompt`: None (padrão) = sem trilha de fundo. "" = quer trilha,
    mas deixa o ScriptWriterAgent escolher o estilo pelo nicho do tema (ver
    models/video.py). Qualquer outro valor = prompt explícito do usuário.
    """
    db = SessionLocal()
    try:
        video = Video(
            channel_id=channel_id,
            status=VideoStatus.PENDING,
            theme=theme,
            music_prompt=music_prompt,
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        video_id = video.id
    finally:
        db.close()

    generate_script_task.delay(video_id)

    return video_id


def approve_script(video_id: int) -> None:
    """Libera o restante da pipeline depois que o roteiro foi revisado —
    chamado pelo endpoint POST /videos/{id}/approve-script.

    Só o chamador decide dar o 'ok' aqui; o próprio status do Video
    (AWAITING_SCRIPT_APPROVAL) é checado na rota antes de chegar nesta
    função, pra não disparar a chain duas vezes num vídeo já aprovado.
    """
    chain(
        generate_scene_narration_task.s(video_id),
        generate_scene_visuals_task.s(),
        generate_background_music_task.s(),
        assemble_video_task.s(),
        generate_thumbnail_task.s(),
        generate_seo_metadata_task.s(),
        copyright_check_task.s(),
    ).apply_async()
