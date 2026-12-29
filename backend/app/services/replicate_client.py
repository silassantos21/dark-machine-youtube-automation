from pathlib import Path

import replicate
import requests

from app.core.config import settings

_client: replicate.Client | None = None


def get_client() -> replicate.Client:
    global _client
    if _client is None:
        _client = replicate.Client(api_token=settings.replicate_api_token)
    return _client


def resolve_url(output) -> str:
    """Normaliza o retorno de client.run() — dependendo do modelo, o SDK devolve
    uma lista, um objeto FileOutput com .url, ou direto uma string."""
    if isinstance(output, list):
        output = output[0]
    if hasattr(output, "url"):
        url = output.url
        return url() if callable(url) else str(url)
    return str(output)


def download(url: str, dest: Path) -> Path:
    response = requests.get(url, timeout=180)
    response.raise_for_status()
    dest.write_bytes(response.content)
    return dest
