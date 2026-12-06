"""create users table

Revision ID: f24af43efa25
Revises: 
Create Date: 2026-12-05 20:44:42.575618

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from src.db.users import Role

# revision identifiers, used by Alembic.
revision: str = 'f24af43efa25'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('username', sa.String, unique=True),
        sa.Column('password_hash', sa.String),
        sa.Column('role', sa.Enum(Role))
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('users')
