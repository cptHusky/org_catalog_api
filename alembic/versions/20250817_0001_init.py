from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geography

revision = '20250817_0001_init'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    op.create_table(
        'activities',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('parent_id', sa.Integer, sa.ForeignKey('activities.id', ondelete="SET NULL"), nullable=True),
        sa.Column('depth', sa.Integer, nullable=False),
        sa.UniqueConstraint('name', 'parent_id', name='uq_activity_name_parent'),
        sa.CheckConstraint('depth >= 1 AND depth <= 3', name='ck_activity_depth_1_3')
    )

    op.create_table(
        'buildings',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('address', sa.String(300), nullable=False),
        sa.Column('latitude', sa.Float, nullable=False),
        sa.Column('longitude', sa.Float, nullable=False),
        sa.Column('location', Geography(geometry_type='POINT', srid=4326), nullable=False),
    )
    op.execute('CREATE INDEX IF NOT EXISTS idx_buildings_location_gix ON buildings USING GIST (location)')

    op.create_table(
        'organizations',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('building_id', sa.Integer, sa.ForeignKey('buildings.id', ondelete="RESTRICT"), nullable=False),
        sa.UniqueConstraint('name', name='uq_org_name')
    )

    op.create_table(
        'phone_numbers',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('organization_id', sa.Integer, sa.ForeignKey('organizations.id', ondelete="CASCADE"), nullable=False),
        sa.Column('phone', sa.String(50), nullable=False),
    )
    op.create_index('ix_phone_numbers_org', 'phone_numbers', ['organization_id'])

    op.create_table(
        'organization_activities',
        sa.Column('organization_id', sa.Integer, sa.ForeignKey('organizations.id', ondelete="CASCADE"), primary_key=True),
        sa.Column('activity_id', sa.Integer, sa.ForeignKey('activities.id', ondelete="CASCADE"), primary_key=True)
    )

    op.execute("""
    INSERT INTO activities (id, name, parent_id, depth) VALUES
        (1, 'Еда', NULL, 1),
        (2, 'Мясная продукция', 1, 2),
        (3, 'Молочная продукция', 1, 2),
        (4, 'Автомобили', NULL, 1),
        (5, 'Грузовые', 4, 2),
        (6, 'Легковые', 4, 2),
        (7, 'Запчасти', 6, 3),
        (8, 'Аксессуары', 6, 3)
    """)

    op.execute("""
    INSERT INTO buildings (id, address, latitude, longitude, location) VALUES
        (1, 'г. Москва, ул. Ленина 1, офис 3', 55.7558, 37.6173, ST_SetSRID(ST_MakePoint(37.6173,55.7558),4326)::geography),
        (2, 'г. Москва, пр-т Мира 10', 55.7810, 37.6320, ST_SetSRID(ST_MakePoint(37.6320,55.7810),4326)::geography),
        (3, 'г. Москва, ул. Арбат 12', 55.7520, 37.5926, ST_SetSRID(ST_MakePoint(37.5926,55.7520),4326)::geography),
        (4, 'г. Москва, Варшавское ш., 100', 55.6145, 37.6204, ST_SetSRID(ST_MakePoint(37.6204,55.6145),4326)::geography)
    """)

    op.execute("""
    INSERT INTO organizations (id, name, building_id) VALUES
        (1, 'ООО "Рога и Копыта"', 1),
        (2, 'ООО "АвтоМир"', 2),
        (3, 'ИП "Ферма Иванова"', 3),
        (4, 'ООО "Грузовик-Сервис"', 4)
    """)

    op.execute("""
    INSERT INTO phone_numbers (organization_id, phone) VALUES
        (1, '2-222-222'),
        (1, '3-333-333'),
        (1, '8-923-666-13-13'),
        (2, '+7-495-100-20-30'),
        (3, '+7-495-222-33-44'),
        (4, '+7-495-777-88-99')
    """)

    op.execute("""
    INSERT INTO organization_activities (organization_id, activity_id) VALUES
        (1, 2),
        (1, 3),
        (2, 6),
        (2, 7),
        (3, 3),
        (4, 5),
        (4, 7)
    """)

def downgrade():
    op.drop_table('organization_activities')
    op.drop_index('ix_phone_numbers_org', table_name='phone_numbers')
    op.drop_table('phone_numbers')
    op.drop_table('organizations')
    op.execute('DROP INDEX IF EXISTS idx_buildings_location_gix')
    op.drop_table('buildings')
    op.drop_table('activities')
