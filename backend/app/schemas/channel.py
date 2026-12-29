from pydantic import BaseModel, ConfigDict, EmailStr


class ChannelConnectIn(BaseModel):
    google_account_email: EmailStr
    name: str | None = None
    # Só vem preenchido no primeiro consentimento (ou quando prompt=consent força reemissão).
    # Quando ausente, o endpoint mantém o refresh token já salvo.
    refresh_token: str | None = None


class ChannelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    google_account_email: str | None
    youtube_channel_id: str | None
    is_active: bool
