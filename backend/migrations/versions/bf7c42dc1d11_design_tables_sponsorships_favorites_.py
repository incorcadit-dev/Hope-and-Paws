"""design tables: sponsorships, favorites, treat shop, timeline, wags

Revision ID: bf7c42dc1d11
Revises: cf1b81e22471
Create Date: 2026-11-05 11:14:38.621806

"""
from alembic import op
import sqlalchemy as sa


revision = 'bf7c42dc1d11'
down_revision = 'cf1b81e22471'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('favorites',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('pet_id', sa.Integer(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', 'pet_id')
    )
    op.create_table('pet_timeline_events',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('pet_id', sa.Integer(), nullable=False),
    sa.Column('position', sa.Integer(), nullable=False),
    sa.Column('emoji', sa.String(length=10), nullable=True),
    sa.Column('title', sa.String(length=100), nullable=False),
    sa.Column('subtitle', sa.String(length=100), nullable=True),
    sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('pet_treats',
    sa.Column('pet_id', sa.Integer(), nullable=False),
    sa.Column('treat_id', sa.Integer(), nullable=False),
    sa.Column('is_favorite', sa.Boolean(), nullable=False),
    sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['treat_id'], ['treats.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('pet_id', 'treat_id')
    )
    op.create_table('sponsorships',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('pet_id', sa.Integer(), nullable=True),
    sa.Column('amount_cents', sa.Integer(), nullable=False),
    sa.Column('kind', sa.String(length=20), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
    sa.Column('cancelled_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['pet_id'], ['pets.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_table('wag_transactions',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('amount', sa.Integer(), nullable=False),
    sa.Column('reason', sa.String(length=30), nullable=False),
    sa.Column('purchase_id', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['purchase_id'], ['purchases.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('pets', schema=None) as batch_op:
        batch_op.add_column(sa.Column('emoji', sa.String(length=10), nullable=True))
        batch_op.add_column(sa.Column('rescue_story', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('really_loves', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('health', sa.JSON(), nullable=True))
        batch_op.add_column(sa.Column('sponsors_goal', sa.Integer(), nullable=False))

    with op.batch_alter_table('purchases', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_purchases_created_at'), ['created_at'], unique=False)

    with op.batch_alter_table('treats', schema=None) as batch_op:
        batch_op.add_column(sa.Column('description', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('category', sa.String(length=20), nullable=False))

    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('tagline', sa.String(length=100), nullable=True))



def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('tagline')

    with op.batch_alter_table('treats', schema=None) as batch_op:
        batch_op.drop_column('category')
        batch_op.drop_column('description')

    with op.batch_alter_table('purchases', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_purchases_created_at'))

    with op.batch_alter_table('pets', schema=None) as batch_op:
        batch_op.drop_column('sponsors_goal')
        batch_op.drop_column('health')
        batch_op.drop_column('really_loves')
        batch_op.drop_column('rescue_story')
        batch_op.drop_column('emoji')

    op.drop_table('wag_transactions')
    op.drop_table('sponsorships')
    op.drop_table('pet_treats')
    op.drop_table('pet_timeline_events')
    op.drop_table('favorites')
