"""Add sample cricket gear"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

products = sa.table(
    "products",
    sa.column("name", sa.Text),
    sa.column("price_paisa", sa.BigInteger),
    sa.column("stock", sa.Integer),
)

# Invented data. Prices are in paisa: 4500000 is Rs 45,000.
SAMPLE_PRODUCTS = [
    {"name": "English willow bat", "price_paisa": 4500000, "stock": 8},
    {"name": "Kashmir willow bat", "price_paisa": 950000, "stock": 25},
    {"name": "Tape ball bat", "price_paisa": 280000, "stock": 40},
    {"name": "Red leather ball", "price_paisa": 180000, "stock": 120},
    {"name": "White leather ball", "price_paisa": 195000, "stock": 90},
    {"name": "Tennis ball, pack of 6", "price_paisa": 120000, "stock": 200},
    {"name": "Batting pads", "price_paisa": 750000, "stock": 18},
    {"name": "Batting gloves", "price_paisa": 380000, "stock": 30},
    {"name": "Wicketkeeping gloves", "price_paisa": 620000, "stock": 12},
    {"name": "Helmet", "price_paisa": 890000, "stock": 15},
    {"name": "Stumps and bails set", "price_paisa": 340000, "stock": 10},
    {"name": "Kit bag", "price_paisa": 560000, "stock": 1},
]


def upgrade() -> None:
    op.bulk_insert(products, SAMPLE_PRODUCTS)


def downgrade() -> None:
    names = [product["name"] for product in SAMPLE_PRODUCTS]
    op.execute(products.delete().where(products.c.name.in_(names)))
