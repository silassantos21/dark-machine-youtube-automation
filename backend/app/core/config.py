from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> parents[3] is the repo root, where the
# shared .env lives (same file the frontend and docker-compose read from).
ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://lofi:lofi@localhost:5432/lofi_machine"
    redis_url: str = "redis://localhost:6379/0"
    anthropic_api_key: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""
    # Compartilhada com o frontend (INTERNAL_API_KEY) — autentica chamadas
    # server-to-server do Next.js para endpoints internos do backend.
    internal_api_key: str = ""

    claude_model: str = "claude-sonnet-4-6"
    # Onde os arquivos gerados ficam localmente antes/depois do upload ao R2 —
    # path relativo ao working dir do processo.
    storage_dir: str = "storage"

    replicate_api_token: str = ""

    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = ""
    r2_endpoint_url: str = ""

    model_config = SettingsConfigDict(
        env_file=ROOT_ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
