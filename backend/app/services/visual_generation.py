import subprocess
from pathlib import Path

from app.services.media_probe import probe_duration
from app.services.replicate_client import download, get_client, resolve_url

IMAGE_MODEL = "black-forest-labs/flux-schnell"

# Zoom lento e crescente (Ken Burns) por cena — diferente do modo Lo-Fi
# anterior, aqui o clipe NÃO precisa dar loop sem costura: cada cena é usada
# uma única vez, na duração exata da narração correspondente, então não há
# mais o requisito de o zoom "voltar ao início" (ver histórico do zoom
# triangular na versão anterior deste arquivo, antes do pivot de 09/12/2026).
MAX_ZOOM = 1.1


def generate_scene_visual(output_dir: Path, visual_prompt: str, scene_index: int, narration_audio_path: Path) -> tuple[Path, Path]:
    """Gera a still de uma cena via FLUX e anima um zoom lento na duração
    exata do áudio de narração já gerado para essa cena."""
    output_dir.mkdir(parents=True, exist_ok=True)
    image_path = output_dir / f"scene_{scene_index}_image.png"
    clip_path = output_dir / f"scene_{scene_index}_clip.mp4"

    output = get_client().run(
        IMAGE_MODEL,
        input={
            "prompt": visual_prompt,
            "aspect_ratio": "16:9",
            "output_format": "png",
            "num_outputs": 1,
        },
        # wait=False evita o modo padrão do SDK, que segura uma única conexão
        # HTTP bloqueada por até 60s esperando o resultado (header `Prefer: wait`)
        # — em cold start isso estoura com "read operation timed out". Com
        # wait=False o SDK faz polling por GETs curtos (client.poll_interval),
        # que tolera bem qualquer duração de fila/cold start.
        wait=False,
    )
    download(resolve_url(output), image_path)

    duration_seconds = probe_duration(narration_audio_path)
    _animate(image_path, clip_path, duration_seconds)
    return image_path, clip_path


def _animate(image_path: Path, output_path: Path, duration_seconds: float) -> None:
    fps = 30
    frames = max(1, round(duration_seconds * fps))
    amplitude = MAX_ZOOM - 1.0
    zoom_expr = f"1+({amplitude})*on/{frames}"

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(image_path),
            "-vf", f"zoompan=z='{zoom_expr}':d={frames}:s=1280x720:fps={fps},format=yuv420p",
            "-t", str(duration_seconds),
            str(output_path),
        ],
        check=True,
        capture_output=True,
    )
