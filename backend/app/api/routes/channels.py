from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import verify_internal_api_key
from app.db.session import get_db
from app.models.channel import Channel
from app.schemas.channel import ChannelConnectIn, ChannelOut

router = APIRouter(prefix="/channels", tags=["channels"])


@router.post(
    "/connect",
    response_model=ChannelOut,
    dependencies=[Depends(verify_internal_api_key)],
)
def connect_channel(payload: ChannelConnectIn, db: Session = Depends(get_db)) -> Channel:
    """Upsert do canal a partir do login Google — chamado pelo callback do NextAuth.

    Idempotente: se o canal já existe (mesmo e-mail), atualiza o refresh_token só
    quando um novo vier (o Google só reemite em consentimentos novos/forçados).
    """
    channel = db.scalar(
        select(Channel).where(Channel.google_account_email == payload.google_account_email)
    )

    if channel is None:
        channel = Channel(
            name=payload.name or payload.google_account_email,
            google_account_email=payload.google_account_email,
        )
        db.add(channel)

    if payload.name:
        channel.name = payload.name
    if payload.refresh_token:
        channel.google_refresh_token = payload.refresh_token
    channel.is_active = True

    db.commit()
    db.refresh(channel)
    return channel
