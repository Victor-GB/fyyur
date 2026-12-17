"""Migrate existing artist genres to artist_genre

Revision ID: 506b16d91f92
Revises: 888229691667
Create Date: 2026-12-16 05:56:59.140241

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "506b16d91f92"
down_revision = "888229691667"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        sa.text(
            """
            INSERT INTO artist_genre (artist_id, genre_id)
            SELECT a.id, g.id
            FROM public."Artist" AS a
            LEFT JOIN public."Genre" AS g
                ON a.genres = g.name
            WHERE a.genres IS NOT NULL
            """
        )
    )


def downgrade():
    op.execute(
        sa.text(
            """
            DELETE FROM public.artist_genre AS ag
            USING public."Artist" AS a
            JOIN public."Genre" AS g
                ON a.genres = g.name
            WHERE ag.artist_id = a.id
              AND ag.genre_id = g.id
            """
        )
    )
