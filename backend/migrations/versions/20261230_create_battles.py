"""create battles"""

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "battles",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("boss_health", sa.Integer(), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_won", sa.Boolean(), nullable=True),
        sa.CheckConstraint("boss_health >= 0", name=op.f("ck_battles_boss_health_not_negative")),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_battles_user_id"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_battles")),
    )
    op.create_index(
        "uq_battles_open_per_user",
        "battles",
        ["user_id"],
        unique=True,
        postgresql_where=sa.text("finished_at IS NULL"),
    )
    op.add_column("attempts", sa.Column("battle_id", sa.Uuid(), nullable=True))
    op.create_index(op.f("ix_attempts_battle_id"), "attempts", ["battle_id"], unique=False)
    op.create_foreign_key(
        op.f("fk_attempts_battle_id"),
        "attempts",
        "battles",
        ["battle_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("fk_attempts_battle_id"), "attempts", type_="foreignkey")
    op.drop_index(op.f("ix_attempts_battle_id"), table_name="attempts")
    op.drop_column("attempts", "battle_id")
    op.drop_table("battles")
