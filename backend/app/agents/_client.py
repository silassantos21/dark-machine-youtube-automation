import json
import re

from anthropic import Anthropic

from app.core.config import settings

_client: Anthropic | None = None

_CODE_FENCE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)


def _get_client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=settings.anthropic_api_key)
    return _client


def _extract_json(text: str) -> dict:
    text = text.strip()
    fence_match = _CODE_FENCE.match(text)
    if fence_match:
        text = fence_match.group(1)
    return json.loads(text)


def call_json(system: str, user_prompt: str, max_tokens: int = 1024) -> dict:
    """Chama o Claude pedindo um JSON e faz o parse de forma tolerante.

    O prefill de assistant (começar a resposta com "{") não é aceito por todos
    os modelos, então em vez disso pedimos JSON explicitamente no prompt e
    removemos cercas de markdown (```json ... ```) se o modelo ainda assim
    envolver a resposta nelas.

    max_tokens tem default baixo (metadados curtos) — chamadores que pedem
    saída longa (ex: roteiro com várias cenas) devem passar um valor maior
    explicitamente, senão o JSON pode ser truncado e o parse falhar.
    """
    response = _get_client().messages.create(
        model=settings.claude_model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return _extract_json(response.content[0].text)
