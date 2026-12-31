"""create skills"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "skills",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("skill", sa.String(length=50), nullable=False),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"], ["users.id"], name=op.f("fk_skills_user_id"), ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("user_id", "skill", name=op.f("pk_skills")),
    )
    # Người chơi có từ trước cũng phải có hai kỹ năng ban đầu, nếu không họ sẽ hết câu hỏi.
    op.execute(
        "INSERT INTO skills (user_id, skill, unlocked_at) "
        "SELECT id, starter, created_at FROM users "
        "CROSS JOIN (VALUES ('python_types'), ('sql_join')) AS starters(starter)"
    )


def downgrade() -> None:
    op.drop_table("skills")
