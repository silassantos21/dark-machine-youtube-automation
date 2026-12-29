"""adiciona status awaiting_script_approval — pausa pra revisão humana do roteiro

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-11

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

old_statuses = (
    "pending",
    "generating_script",
    "generating_visuals",
    "generating_narration",
    "assembling",
    "generating_thumbnail",
    "uploading",
    "published",
    "failed",
)
new_statuses = (
    "pending",
    "generating_script",
    "awaiting_script_approval",
    "generating_visuals",
    "generating_narration",
    "assembling",
    "generating_thumbnail",
    "uploading",
    "published",
    "failed",
)


def upgrade() -> None:
    # DROP DEFAULT antes de tudo — sem isso o DROP TYPE falha porque o
    # default da coluna ainda referencia o tipo antigo (ver mesmo fix em
    # 0003_dark_mode_pivot.py, testado ao vivo em 11/12/2026).
    op.execute("ALTER TABLE videos ALTER COLUMN status DROP DEFAULT")
    op.execute("ALTER TABLE videos ALTER COLUMN status TYPE VARCHAR USING status::text")
    op.execute("DROP TYPE videostatus")
    new_enum = sa.Enum(*new_statuses, name="videostatus")
    new_enum.create(op.get_bind())
    op.execute(
        "ALTER TABLE videos ALTER COLUMN status TYPE videostatus USING status::videostatus"
    )
    op.execute("ALTER TABLE videos ALTER COLUMN status SET DEFAULT 'pending'")


def downgrade() -> None:
    op.execute("ALTER TABLE videos ALTER COLUMN status DROP DEFAULT")
    op.execute("ALTER TABLE videos ALTER COLUMN status TYPE VARCHAR USING status::text")
    op.execute("DROP TYPE videostatus")
    old_enum = sa.Enum(*old_statuses, name="videostatus")
    old_enum.create(op.get_bind())
    op.execute(
        "ALTER TABLE videos ALTER COLUMN status TYPE videostatus USING status::videostatus"
    )
    op.execute("ALTER TABLE videos ALTER COLUMN status SET DEFAULT 'pending'")
