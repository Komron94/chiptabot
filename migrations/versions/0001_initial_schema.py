"""initial_schema"""

from alembic import op
import sqlalchemy as sa


revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'matches',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('slug', sa.String(length=80), nullable=False),
        sa.Column('title', sa.String(length=160), nullable=False),
        sa.Column('stadium', sa.String(length=120), nullable=False),
        sa.Column('starts_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('sale_opens_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('sale_closes_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('on_sale', sa.Boolean(), nullable=False),
        sa.CheckConstraint('sale_opens_at < sale_closes_at', name='match_sale_window'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug'),
    )
    op.create_table(
        'telegram_exchanges',
        sa.Column('digest', sa.String(length=64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('digest'),
    )
    op.create_index(op.f('ix_telegram_exchanges_expires_at'), 'telegram_exchanges', ['expires_at'], unique=False)
    op.create_table(
        'sectors',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('match_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.String(length=16), nullable=False),
        sa.Column('name', sa.String(length=80), nullable=False),
        sa.Column('gate', sa.String(length=24), nullable=False),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('match_id', 'code', name='sector_match_code'),
    )
    op.create_table(
        'seats',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('sector_id', sa.Integer(), nullable=False),
        sa.Column('row', sa.Integer(), nullable=False),
        sa.Column('number', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['sector_id'], ['sectors.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sector_id', 'row', 'number', name='seat_sector_position'),
    )
    op.create_table(
        'tariffs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('sector_id', sa.Integer(), nullable=False),
        sa.Column('ticket_type', sa.String(length=40), nullable=False),
        sa.Column('amount_minor', sa.BigInteger(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.CheckConstraint('amount_minor > 0 AND version > 0', name='tariff_amount_and_version'),
        sa.ForeignKeyConstraint(['sector_id'], ['sectors.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sector_id', 'ticket_type', name='tariff_sector_type'),
    )
    op.create_table(
        'orders',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('buyer_id', sa.BigInteger(), nullable=False),
        sa.Column('match_id', sa.Integer(), nullable=False),
        sa.Column('seat_id', sa.Integer(), nullable=False),
        sa.Column('tariff_id', sa.Integer(), nullable=False),
        sa.Column('tariff_version', sa.Integer(), nullable=False),
        sa.Column('ticket_type', sa.String(length=40), nullable=False),
        sa.Column('idempotency_key', sa.String(length=100), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('amount_minor', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('HELD', 'PAYMENT_PENDING', 'PAID', 'EXPIRED')", name='order_status'),
        sa.CheckConstraint('amount_minor > 0 AND expires_at > created_at', name='order_amount_and_window'),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id']),
        sa.ForeignKeyConstraint(['seat_id'], ['seats.id']),
        sa.ForeignKeyConstraint(['tariff_id'], ['tariffs.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('buyer_id', 'idempotency_key', name='order_buyer_intent'),
    )
    op.create_index('ix_order_buyer_match', 'orders', ['buyer_id', 'match_id'], unique=False)
    op.create_index('ix_order_held_expiry', 'orders', ['expires_at'], unique=False, postgresql_where=sa.text("status = 'HELD'"))
    op.create_index('uq_order_live_seat', 'orders', ['seat_id'], unique=True, postgresql_where=sa.text("status IN ('HELD', 'PAYMENT_PENDING', 'PAID')"))
    op.create_table(
        'outbox',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Uuid(), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('attempts', sa.Integer(), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('order_id'),
    )
    op.create_index('ix_outbox_ready', 'outbox', ['available_at'], unique=False, postgresql_where=sa.text('sent_at IS NULL'))
    op.create_table(
        'payments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Uuid(), nullable=False),
        sa.Column('provider', sa.String(length=32), nullable=False),
        sa.Column('reference', sa.String(length=100), nullable=False),
        sa.Column('amount_minor', sa.BigInteger(), nullable=False),
        sa.Column('recorded_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('amount_minor > 0', name='payment_amount'),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('order_id'),
        sa.UniqueConstraint('reference'),
    )
    op.create_table(
        'tickets',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('order_id', sa.Uuid(), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['order_id'], ['orders.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('order_id'),
    )
    op.create_table(
        'scans',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('ticket_id', sa.Uuid(), nullable=False),
        sa.Column('result', sa.String(length=24), nullable=False),
        sa.ForeignKeyConstraint(['ticket_id'], ['tickets.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_scans_ticket_id'), 'scans', ['ticket_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_scans_ticket_id'), table_name='scans')
    op.drop_table('scans')
    op.drop_table('tickets')
    op.drop_table('payments')
    op.drop_index('ix_outbox_ready', table_name='outbox', postgresql_where=sa.text('sent_at IS NULL'))
    op.drop_table('outbox')
    op.drop_index('uq_order_live_seat', table_name='orders', postgresql_where=sa.text("status IN ('HELD', 'PAYMENT_PENDING', 'PAID')"))
    op.drop_index('ix_order_held_expiry', table_name='orders', postgresql_where=sa.text("status = 'HELD'"))
    op.drop_index('ix_order_buyer_match', table_name='orders')
    op.drop_table('orders')
    op.drop_table('tariffs')
    op.drop_table('seats')
    op.drop_table('sectors')
    op.drop_index(op.f('ix_telegram_exchanges_expires_at'), table_name='telegram_exchanges')
    op.drop_table('telegram_exchanges')
    op.drop_table('matches')
