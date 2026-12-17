"""Populate genrey catalogue

Revision ID: fa2ace65704b
Revises: 154c87dd5a4b
Create Date: 2026-12-14 16:34:13.733811

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "fa2ace65704b"
down_revision = "154c87dd5a4b"
branch_labels = None
depends_on = None

GENRE_NAMES = (
    "Alternative",
    "Blues",
    "Classical",
    "Country",
    "Electronic",
    "Folk",
    "Funk",
    "Hip-Hop",
    "Heavy Metal",
    "Instrumental",
    "Jazz",
    "Musical Theatre",
    "Pop",
    "Punk",
    "R&B",
    "Reggae",
    "Rock n Roll",
    "Soul",
    "Other",
)

genre = sa.table(
    "Genre",
    sa.column("name", sa.String(120)),
)


def upgrade():
    op.bulk_insert(
        genre,
        [{"name": name} for name in GENRE_NAMES],
    )


def downgrade():
    op.execute(genre.delete().where(genre.c.name.in_(GENRE_NAMES)))
