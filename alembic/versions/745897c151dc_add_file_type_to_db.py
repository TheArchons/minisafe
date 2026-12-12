"""add file type to db

Revision ID: 745897c151dc
Revises: 280ca4252421
Create Date: 2026-12-11 07:44:53.742175

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '745897c151dc'
down_revision: Union[str, Sequence[str], None] = '280ca4252421'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('files', sa.Column('file_type', sa.String(), nullable=True))
    op.execute(sa.text("UPDATE files SET file_type = 'application/octet-stream'"))
    op.alter_column('files', 'file_type', nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('files', 'file_type')
