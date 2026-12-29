import subprocess
from pathlib import Path

from app.services.media_probe import probe_duration

# Fade curto (pra preto/silêncio) no início e fim de cada cena, em vez de um
# crossfade real entre imagens diferentes — xfade encadeado em N clipes de
# duração variável é bem mais frágil de acertar sem poder validar ao vivo
# contra os arquivos reais, e o resultado perceptível (transição suave, sem
# corte seco) é equivalente pra esse formato de vídeo narrado por cenas.
FADE_SECONDS = 0.4

# Trilha de fundo bem mais baixa que a narração — ela é só atmosfera, qualquer
# que seja o estilo escolhido pro nicho do vídeo (ver suggested_music_prompt
# em agents/script_writer.py), nunca deve competir com a fala em primeiro plano.
MUSIC_VOLUME_DB = -22


def assemble_scene_clip(visual_clip_path: Path, narration_audio_path: Path, output_path: Path) -> Path:
    """Junta o clipe mudo (Ken Burns) de uma cena com sua narração, aplicando
    fade in/out curto nos dois, pronto pra concatenar com as outras cenas."""
    duration = probe_duration(narration_audio_path)
    fade_out_start = max(0.0, duration - FADE_SECONDS)

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(visual_clip_path),
            "-i", str(narration_audio_path),
            "-filter_complex",
            f"[0:v]fade=t=in:st=0:d={FADE_SECONDS},fade=t=out:st={fade_out_start}:d={FADE_SECONDS}[v];"
            f"[1:a]afade=t=in:st=0:d={FADE_SECONDS},afade=t=out:st={fade_out_start}:d={FADE_SECONDS}[a]",
            "-map", "[v]", "-map", "[a]",
            "-t", str(duration),
            "-c:v", "libx264", "-c:a", "aac",
            str(output_path),
        ],
        check=True,
        capture_output=True,
    )
    return output_path


def concat_scene_clips(scene_clip_paths: list[Path], output_path: Path) -> Path:
    """Concatena os clipes (já com narração embutida) na ordem do roteiro."""
    list_file = output_path.parent / "_scenes_concat_list.txt"
    list_file.write_text("\n".join(f"file '{p.name}'" for p in scene_clip_paths))
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", list_file.name,
            "-c", "copy",
            output_path.name,
        ],
        check=True,
        capture_output=True,
        cwd=str(output_path.parent),
    )
    return output_path


def mix_background_music(narrated_video_path: Path, music_path: Path, output_path: Path) -> Path:
    """Mistura a trilha de fundo (em loop até cobrir a duração do vídeo) por
    baixo do áudio já presente (narração), bem mais baixa, com loudnorm final."""
    duration = probe_duration(narrated_video_path)
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(narrated_video_path),
            "-stream_loop", "-1", "-i", str(music_path),
            "-filter_complex",
            f"[1:a]volume={MUSIC_VOLUME_DB}dB[music];"
            "[0:a][music]amix=inputs=2:duration=first:dropout_transition=0[mixed];"
            "[mixed]loudnorm=I=-16:TP=-1.5:LRA=11[out]",
            "-map", "0:v", "-map", "[out]",
            "-t", str(duration),
            "-c:v", "copy", "-c:a", "aac",
            str(output_path),
        ],
        check=True,
        capture_output=True,
    )
    return output_path
