"""make users columns not null

Revision ID: 622a1ad0508c
Revises: f24af43efa25
Create Date: 2026-12-06 07:18:23.828456

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '622a1ad0508c'
down_revision: Union[str, Sequence[str], None] = 'f24af43efa25'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.alter_column('users', 'username',
                    existing_type=sa.VARCHAR(),
                    nullable=False)
    op.alter_column('users', 'password_hash',
                    existing_type=sa.VARCHAR(),
                    nullable=False)
    op.alter_column('users', 'role',
                    existing_type=postgresql.ENUM('admin', 'user', name='role'),
                    nullable=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.alter_column('users', 'role',
                    existing_type=postgresql.ENUM('admin', 'user', name='role'),
                    nullable=True)
    op.alter_column('users', 'password_hash',
                    existing_type=sa.VARCHAR(),
                    nullable=True)
    op.alter_column('users', 'username',
                    existing_type=sa.VARCHAR(),
                    nullable=True)
