import subprocess
from pathlib import Path

from app.services.audio_mixing import mix_music
from app.services.replicate_client import download, get_client, resolve_url

# meta/musicgen não é um "modelo oficial" da Replicate (is_official: false), então
# precisa da versão fixa no formato owner/model:hash — sem isso a API devolve 404.
# Hash obtido direto de GET /v1/models/meta/musicgen (latest_version.id) em 04/08/2026.
MODEL = "meta/musicgen:671ac645ce5e552cc63a54a2bbff63fcf798043055d2dac5fc9e36a837eedcfb"

# MusicGen degrada em qualidade em gerações muito longas de uma vez só — o vídeo
# final (1h-8h) é montado repetindo esse trecho em loop no FFmpeg, não gerando
# horas de áudio de uma vez. Esse teto é intencional, não uma limitação a remover.
MAX_SINGLE_GENERATION_SECONDS = 30

# 3 segmentos gerados por CONTINUAÇÃO real (não 3 clipes independentes
# crossfadeados) — o MusicGen suporta `continuation=True` + `input_audio`, onde
# cada novo segmento é gerado condicionado no fim do anterior, produzindo música
# genuinamente contínua (mesma melodia/harmonia evoluindo) em vez de 3 ideias
# musicais desconectadas tentando ser disfarçadas por um crossfade. Testado
# empiricamente em 12/08/2026: a saída da continuação é só o áudio NOVO (não
# inclui o trecho de contexto), então os segmentos concatenam direto.
NUM_SEGMENTS = 3
CONTINUATION_CONTEXT_SECONDS = 10

BPM = 80
# Crossfade curto só pra remover qualquer clique de borda entre segmentos que já
# são continuação um do outro (não precisam de um crossfade musical longo).
INTERNAL_CROSSFADE_SECONDS = 0.5
# Crossfade mais longo (3 batidas a 80 BPM) só no ponto de "costura" do loop —
# fim do último segmento reencontrando o início do primeiro, os dois únicos
# pontos do áudio que NÃO são continuação um do outro. Sem isso, o
# `-stream_loop` do FFmpeg em video_assembly.py repete o arquivo com um corte
# seco nesse ponto, não importa quão bem os segmentos internos estejam
# costurados — isso era o principal motivo da transição ainda soar ruim mesmo
# depois do primeiro crossfade interno (ver SPRINTS.md, 12/08/2026).
LOOP_SEAM_CROSSFADE_SECONDS = 3 * (60 / BPM)


def generate_music(output_dir: Path, prompt: str, duration_seconds: int = 30) -> Path:
    """Gera NUM_SEGMENTS segmentos por continuação (música genuinamente
    contínua), costura o loop pra não ter corte seco no ponto de repetição, e
    aplica a cadeia de EQ/dinâmica que amacia a percussão e valoriza a melodia.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    clip_seconds = min(duration_seconds, MAX_SINGLE_GENERATION_SECONDS)

    segment_paths = []
    previous_path = None
    for i in range(NUM_SEGMENTS):
        dest = output_dir / f"audio_segment_{i}.wav"
        if previous_path is None:
            _generate_clip(dest, prompt, clip_seconds)
        else:
            _generate_continuation_clip(dest, prompt, clip_seconds, previous_path)
        segment_paths.append(dest)
        previous_path = dest

    core_path = output_dir / "audio_core.wav"
    _stitch_continuous(segment_paths, core_path)

    looped_path = output_dir / "audio_looped.wav"
    _make_seamless_loop(core_path, looped_path)

    audio_path = output_dir / "audio.wav"
    mix_music(looped_path, audio_path)
    return audio_path


def _generate_clip(dest: Path, prompt: str, duration_seconds: int) -> Path:
    return _run_musicgen(dest, {
        "prompt": prompt,
        "model_version": "stereo-large",
        "duration": duration_seconds,
        "output_format": "wav",
        "normalization_strategy": "loudness",
    })


def _generate_continuation_clip(dest: Path, prompt: str, duration_seconds: int, previous_clip: Path) -> Path:
    return _run_musicgen(dest, {
        "prompt": prompt,
        "model_version": "stereo-large",
        "duration": duration_seconds,
        "output_format": "wav",
        "normalization_strategy": "loudness",
        "input_audio": previous_clip,
        "continuation": True,
        "continuation_start": max(0, duration_seconds - CONTINUATION_CONTEXT_SECONDS),
        "continuation_end": duration_seconds,
    })


def _run_musicgen(dest: Path, input_params: dict) -> Path:
    output = get_client().run(
        MODEL,
        input=input_params,
        # wait=False evita o modo padrão do SDK, que segura uma única conexão
        # HTTP bloqueada por até 60s esperando o resultado (header `Prefer: wait`)
        # — em cold start isso estoura com "read operation timed out". Com
        # wait=False o SDK faz polling por GETs curtos (client.poll_interval),
        # que tolera bem qualquer duração de fila/cold start.
        wait=False,
    )
    download(resolve_url(output), dest)
    return dest


def _stitch_continuous(paths: list[Path], output_path: Path) -> Path:
    """Concatena segmentos que já são continuação um do outro — só um
    crossfade curto pra remover clique de borda, não uma transição musical."""
    _crossfade_chain(paths, output_path, INTERNAL_CROSSFADE_SECONDS)
    return output_path


def _make_seamless_loop(core_path: Path, output_path: Path) -> Path:
    """Costura o fim do trecho de volta no início, pra `-stream_loop` do FFmpeg
    (em video_assembly.py) repetir sem corte seco. Técnica padrão de loop de
    áudio: crossfade(cauda, cabeça) vira o novo "fim" do arquivo, que agora
    termina exatamente onde o meio do trecho original começa — looping sem
    costura.

    As 3 pontas (cabeça/meio/cauda) são geradas como arquivos FÍSICOS
    separados antes do crossfade, de propósito — descoberto em teste manual
    (12/08/2026) que derivar cabeça e cauda do mesmo `-i` de origem dentro de
    um único filter_complex faz o FFmpeg encerrar a decodificação cedo demais
    assim que o ramo mais curto (cabeça) termina, cortando o fornecimento pro
    ramo da cauda antes da hora — o crossfade saía vazio/truncado sem erro
    nenhum no log. Usar 3 chamadas separadas de ffmpeg evita esse problema.
    """
    duration = _probe_duration(core_path)
    x = LOOP_SEAM_CROSSFADE_SECONDS
    middle_end = duration - x
    workdir = core_path.parent

    head_path = workdir / "_loop_head.wav"
    middle_path = workdir / "_loop_middle.wav"
    tail_path = workdir / "_loop_tail.wav"
    seam_path = workdir / "_loop_seam.wav"

    _atrim(core_path, head_path, 0, x)
    _atrim(core_path, middle_path, x, middle_end)
    _atrim(core_path, tail_path, middle_end, duration)

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", tail_path.name, "-i", head_path.name,
            "-filter_complex", f"[0:a][1:a]acrossfade=d={x}:curve1=qsin:curve2=qsin[seam]",
            "-map", "[seam]",
            seam_path.name,
        ],
        check=True,
        capture_output=True,
        cwd=str(workdir),
    )

    _concat_files([middle_path, seam_path], output_path)
    return output_path


def _atrim(src: Path, dest: Path, start: float, end: float) -> Path:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", src.name,
            "-filter_complex", f"[0:a]atrim=start={start}:end={end},asetpts=PTS-STARTPTS[out]",
            "-map", "[out]",
            dest.name,
        ],
        check=True,
        capture_output=True,
        cwd=str(src.parent),
    )
    return dest


def _concat_files(paths: list[Path], output_path: Path) -> Path:
    list_file = output_path.parent / "_loop_concat_list.txt"
    list_file.write_text("\n".join(f"file '{p.name}'" for p in paths))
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


def _crossfade_chain(paths: list[Path], output_path: Path, crossfade_seconds: float) -> Path:
    trim = "silenceremove=start_periods=1:start_duration=0:start_threshold=-50dB:stop_periods=1:stop_duration=0:stop_threshold=-50dB"
    filter_parts = [f"[{i}:a]{trim}[a{i}]" for i in range(len(paths))]

    chain_label = "a0"
    for i in range(1, len(paths)):
        out_label = f"ab{i}" if i < len(paths) - 1 else "out"
        filter_parts.append(
            f"[{chain_label}][a{i}]acrossfade=d={crossfade_seconds}:curve1=qsin:curve2=qsin[{out_label}]"
        )
        chain_label = out_label

    subprocess.run(
        [
            "ffmpeg", "-y",
            *[arg for p in paths for arg in ("-i", p.name)],
            "-filter_complex", ";".join(filter_parts),
            "-map", "[out]",
            output_path.name,
        ],
        check=True,
        capture_output=True,
        cwd=str(output_path.parent),
    )
    return output_path


def _probe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path.name],
        check=True,
        capture_output=True,
        text=True,
        cwd=str(path.parent),
    )
    return float(result.stdout.strip())
