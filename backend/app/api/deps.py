from fastapi import Header, HTTPException, status

from app.core.config import settings


def verify_internal_api_key(x_internal_api_key: str = Header(...)) -> None:
    """Protege endpoints internos (chamados só pelo backend do Next.js, nunca pelo navegador).

    Sem isso, qualquer request anônimo poderia gravar um refresh_token arbitrário
    na tabela channels — e esse token dá acesso de upload ao canal do YouTube.
    """
    if not settings.internal_api_key or x_internal_api_key != settings.internal_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid internal API key")
