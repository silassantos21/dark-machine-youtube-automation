import subprocess
from pathlib import Path


def probe_duration(path: Path) -> float:
    """Duração em segundos de um arquivo de áudio/vídeo via ffprobe.

    Usada pela pipeline "dark" para dimensionar o clipe visual de cada cena
    pela duração real da narração gerada (áudio de TTS não tem duração fixa
    como os 30s do MusicGen) — ver generate_scene_visuals_task em
    tasks/pipeline.py.
    """
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())
