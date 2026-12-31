"""update chunking strategy constraint

Revision ID: ce19325917db
Revises: 767a1c2f7880
"""

from typing import Sequence, Union

from alembic import op

revision: str = "ce19325917db"
down_revision: Union[str, Sequence[str], None] = "767a1c2f7880"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_constraint(
        "check_chunking_strategy",
        "documents",
        type_="check",
    )

    op.create_check_constraint(
        "check_chunking_strategy",
        "documents",
        "chunking_strategy IN ('recursive', 'paragraph')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "check_chunking_strategy",
        "documents",
        type_="check",
    )

    op.create_check_constraint(
        "check_chunking_strategy",
        "documents",
        "chunking_strategy IN ('recursive', 'fixed_size')",
    )