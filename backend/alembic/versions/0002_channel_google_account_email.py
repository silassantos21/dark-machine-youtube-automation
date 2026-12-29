"""adiciona google_account_email em channels

Revision ID: 0002
Revises: 0001
Create Date: 2026-08-04

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("channels", sa.Column("google_account_email", sa.String(length=255), nullable=True))
    op.create_unique_constraint(
        "uq_channels_google_account_email", "channels", ["google_account_email"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_channels_google_account_email", "channels", type_="unique")
    op.drop_column("channels", "google_account_email")
