"""create reviews"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "reviews",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("question_id", sa.Uuid(), nullable=False),
        sa.Column("passed", sa.Integer(), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["question_id"], ["questions.id"], name=op.f("fk_reviews_question_id")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_reviews_user_id"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_reviews")),
        sa.UniqueConstraint("user_id", "question_id", name="uq_reviews_user_question"),
    )
    op.create_index("ix_reviews_user_id_due_at", "reviews", ["user_id", "due_at"], unique=False)
    op.create_index(op.f("ix_reviews_question_id"), "reviews", ["question_id"], unique=False)
    op.add_column("attempts", sa.Column("review_id", sa.Uuid(), nullable=True))
    op.create_index(op.f("ix_attempts_review_id"), "attempts", ["review_id"], unique=False)
    op.create_foreign_key(
        op.f("fk_attempts_review_id"),
        "attempts",
        "reviews",
        ["review_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("fk_attempts_review_id"), "attempts", type_="foreignkey")
    op.drop_index(op.f("ix_attempts_review_id"), table_name="attempts")
    op.drop_column("attempts", "review_id")
    op.drop_table("reviews")
