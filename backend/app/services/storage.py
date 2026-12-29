from pathlib import Path

import boto3

from app.core.config import settings

_client = None


def get_r2_client():
    global _client
    if _client is None:
        _client = boto3.client(
            "s3",
            endpoint_url=settings.r2_endpoint_url,
            aws_access_key_id=settings.r2_access_key_id,
            aws_secret_access_key=settings.r2_secret_access_key,
            region_name="auto",
        )
    return _client


def upload_video(local_path: Path, key: str) -> str:
    """Envia o vídeo final pro R2 e devolve a key do objeto — não uma URL pública,
    o bucket não é público. O worker de upload ao YouTube (Sprint 2, próxima etapa)
    baixa de volta usando essas mesmas credenciais antes de enviar pra API do YouTube."""
    get_r2_client().upload_file(str(local_path), settings.r2_bucket_name, key)
    return key
