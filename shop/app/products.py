from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel
from sqlalchemy import BigInteger, Column, Integer, MetaData, Table, Text, func, select

from app.database import get_engine

router = APIRouter()

products = Table(
    "products",
    MetaData(),
    Column("id", Integer, primary_key=True),
    Column("name", Text, nullable=False),
    Column("price_paisa", BigInteger, nullable=False),
    Column("stock", Integer, nullable=False),
)


class Product(BaseModel):
    id: int
    name: str
    price_paisa: int
    stock: int


class ProductPage(BaseModel):
    items: list[Product]
    total: int
    limit: int
    offset: int


@router.get("/products")
def list_products(
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0, le=10_000)] = 0,
) -> ProductPage:
    """Return one page. limit is the page size, offset is how many to skip."""
    # Without a fixed order, a product could appear on two pages or on none.
    page = select(products).order_by(products.c.id).limit(limit).offset(offset)
    count = select(func.count()).select_from(products)

    with get_engine().connect() as connection:
        rows = connection.execute(page).mappings().all()
        total = connection.execute(count).scalar_one()

    items = [Product.model_validate(dict(row)) for row in rows]
    return ProductPage(items=items, total=total, limit=limit, offset=offset)
