import subprocess
from pathlib import Path

# Cadeia de EQ/dinâmica baseada em pesquisa sobre mixagem lo-fi/ambient real
# (ver SPRINTS.md, 12/08/2026) — o MusicGen devolve um único stereo mix, sem
# stems separados, então não dá pra isolar "só a bateria" com precisão
# cirúrgica; a estratégia é a mesma usada em masterização (não mixagem) de
# lo-fi: moldar o espectro geral pra tirar a agressividade da percussão e
# valorizar o corpo melódico, em vez de processar instrumentos individualmente.
#
# - highpass ~90Hz + lowpass ~13kHz: "warmth over clarity", tira sub-grave e
#   agudo estridente que não fazem parte do caráter lo-fi (fontes citam corte
#   de agudo em ~12-15kHz como parte do som "abafado" característico do gênero).
# - dip em ~3kHz (banda onde vive o "snap"/clareza do snare, mas que também é
#   presença de piano/voz): atenuar essa faixa reduz especificamente a agressão
#   percussiva sem cortar o corpo grave/médio da melodia.
# - compressor com attack rápido: amacia transientes (o "golpe" de kick/snare
#   é o pico mais rápido do sinal) sem precisar isolar a bateria — é a mesma
#   lógica de um compressor de bus/master, não side-chain (que exigiria stems).
HIGHPASS_HZ = 90
LOWPASS_HZ = 13000
PERCUSSION_DIP_HZ = 3000
PERCUSSION_DIP_DB = -4
PERCUSSION_DIP_WIDTH_HZ = 1500


def mix_music(input_path: Path, output_path: Path) -> Path:
    """Aplica a cadeia de EQ/dinâmica que amacia a percussão e valoriza a
    melodia, ANTES do loudnorm final feito em video_assembly.py (loudnorm
    normaliza nível, essa etapa molda tom e transiente — são complementares,
    não redundantes)."""
    filters = (
        f"highpass=f={HIGHPASS_HZ},"
        f"lowpass=f={LOWPASS_HZ},"
        f"equalizer=f={PERCUSSION_DIP_HZ}:t=q:w={PERCUSSION_DIP_WIDTH_HZ / PERCUSSION_DIP_HZ}:g={PERCUSSION_DIP_DB},"
        "acompressor=threshold=0.1:ratio=3:attack=5:release=200:makeup=2"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(input_path), "-af", filters, str(output_path)],
        check=True,
        capture_output=True,
    )
    return output_path
