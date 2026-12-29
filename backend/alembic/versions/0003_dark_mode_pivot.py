"""pivot de lo-fi 24/7 para roteiro "dark": tabela scenes, campos de Video

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-09

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

old_statuses = (
    "pending",
    "generating_music",
    "generating_visual",
    "assembling",
    "uploading",
    "published",
    "failed",
)
new_statuses = (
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


def upgrade() -> None:
    # videostatus ganhou/trocou membros — Postgres não deixa alterar um enum
    # usado por uma coluna "dentro" de uma transação simples, então o caminho
    # padrão é: coluna vira TEXT, tipo antigo é descartado, tipo novo é criado,
    # coluna volta a apontar pra ele. DROP DEFAULT precisa vir primeiro —
    # testado ao vivo em 11/12/2026: sem isso o DROP TYPE falha porque o
    # default da coluna ('pending'::videostatus) ainda referencia o tipo
    # antigo mesmo depois da coluna já estar em VARCHAR.
    op.execute("ALTER TABLE videos ALTER COLUMN status DROP DEFAULT")
    op.execute("ALTER TABLE videos ALTER COLUMN status TYPE VARCHAR USING status::text")
    op.execute("DROP TYPE videostatus")
    new_enum = sa.Enum(*new_statuses, name="videostatus")
    new_enum.create(op.get_bind())
    op.execute(
        "ALTER TABLE videos ALTER COLUMN status TYPE videostatus USING status::videostatus"
    )
    op.execute("ALTER TABLE videos ALTER COLUMN status SET DEFAULT 'pending'")

    op.add_column("videos", sa.Column("theme", sa.Text(), nullable=True))
    op.add_column("videos", sa.Column("script", sa.Text(), nullable=True))
    op.add_column("videos", sa.Column("thumbnail_prompt", sa.Text(), nullable=True))
    op.add_column("videos", sa.Column("thumbnail_filename", sa.Text(), nullable=True))
    op.drop_column("videos", "visual_prompt")
    op.drop_column("videos", "suno_track_id")

    op.create_table(
        "scenes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("video_id", sa.Integer(), sa.ForeignKey("videos.id"), nullable=False),
        sa.Column("order", sa.Integer(), nullable=False),
        sa.Column("narration_text", sa.Text(), nullable=False),
        sa.Column("visual_prompt", sa.Text(), nullable=False),
        sa.Column("duration_seconds", sa.Float(), nullable=True),
        sa.Column("image_filename", sa.Text(), nullable=True),
        sa.Column("audio_filename", sa.Text(), nullable=True),
        sa.Column("clip_filename", sa.Text(), nullable=True),
    )
    op.create_index("ix_scenes_video_id", "scenes", ["video_id"])


def downgrade() -> None:
    op.drop_index("ix_scenes_video_id", table_name="scenes")
    op.drop_table("scenes")

    op.add_column("videos", sa.Column("visual_prompt", sa.Text(), nullable=True))
    op.add_column("videos", sa.Column("suno_track_id", sa.String(length=120), nullable=True))
    op.drop_column("videos", "thumbnail_filename")
    op.drop_column("videos", "thumbnail_prompt")
    op.drop_column("videos", "script")
    op.drop_column("videos", "theme")

    op.execute("ALTER TABLE videos ALTER COLUMN status DROP DEFAULT")
    op.execute("ALTER TABLE videos ALTER COLUMN status TYPE VARCHAR USING status::text")
    op.execute("DROP TYPE videostatus")
    old_enum = sa.Enum(*old_statuses, name="videostatus")
    old_enum.create(op.get_bind())
    op.execute(
        "ALTER TABLE videos ALTER COLUMN status TYPE videostatus USING status::videostatus"
    )
    op.execute("ALTER TABLE videos ALTER COLUMN status SET DEFAULT 'pending'")
