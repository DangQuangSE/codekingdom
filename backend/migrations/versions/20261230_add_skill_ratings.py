"""add skill ratings"""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("skills", sa.Column("rating", sa.Double(), nullable=True))
    op.add_column(
        "skills", sa.Column("answered_count", sa.Integer(), server_default="0", nullable=False)
    )


def downgrade() -> None:
    op.drop_column("skills", "answered_count")
    op.drop_column("skills", "rating")
