from pathlib import Path

from app.services.replicate_client import download, get_client, resolve_url
from app.services.visual_generation import IMAGE_MODEL


def generate_thumbnail(output_dir: Path, thumbnail_prompt: str) -> Path:
    """Gera a imagem de thumbnail — mesma FLUX usada nas cenas, mas sem
    animação: a thumbnail é estática."""
    output_dir.mkdir(parents=True, exist_ok=True)
    thumbnail_path = output_dir / "thumbnail.png"

    output = get_client().run(
        IMAGE_MODEL,
        input={
            "prompt": thumbnail_prompt,
            "aspect_ratio": "16:9",
            "output_format": "png",
            "num_outputs": 1,
        },
        wait=False,
    )
    download(resolve_url(output), thumbnail_path)
    return thumbnail_path
