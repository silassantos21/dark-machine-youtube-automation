from pathlib import Path

from app.services.replicate_client import download, get_client, resolve_url

# Kokoro-82M: modelo de TTS open-weight, cobrado por tempo de GPU (T4) no
# Replicate em vez de por caractere — sai bem mais barato que ElevenLabs
# para narração longa (ver comparação de custo em SPRINTS.md, 09/12/2026),
# na troca de menos expressividade dramática que um modelo comercial teria.
#
# "kjjk10/kokoro-82m" é um fork comunitário (não um modelo oficial da
# Replicate) — AINDA NÃO VALIDADO AO VIVO com crédito real, diferente do
# MusicGen/FLUX que já passaram por esse teste (ver music_generation.py,
# visual_generation.py). Resolvemos a versão dinamicamente (em vez de
# hardcodar um hash, como foi feito pro MusicGen) porque não temos como
# confirmar o hash certo sem rodar — se esse fork específico não servir ou
# sair do ar, troque MODEL_OWNER/MODEL_NAME por outro fork de Kokoro ou por
# "lucataco/xtts-v2" (mais caro, mas mais maduro/testado).
MODEL_OWNER = "kjjk10"
MODEL_NAME = "kokoro-82m"
VOICE = "am_adam"  # voz grave em inglês americano — trocar se a narração for em português


def generate_narration(output_path: Path, text: str) -> Path:
    model_version = _resolve_latest_version()
    output = get_client().run(
        f"{MODEL_OWNER}/{MODEL_NAME}:{model_version}",
        input={"text": text, "voice": VOICE},
        wait=False,
    )
    download(resolve_url(output), output_path)
    return output_path


def _resolve_latest_version() -> str:
    model = get_client().models.get(f"{MODEL_OWNER}/{MODEL_NAME}")
    return model.latest_version.id
