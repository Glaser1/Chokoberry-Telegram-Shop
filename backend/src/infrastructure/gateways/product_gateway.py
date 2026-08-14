from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.application.interfaces import ProductReader
from src.domain.entities import Product
from src.infrastructure import models


class ProductGateway(ProductReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, product_id: int) -> Product | None:
        stmt = select(models.Product).where(models.Product.id == product_id)
        result = await self._session.execute(stmt)
        product = result.scalars().first()

        if not product:
            return None

        return Product(
            name=product.name,
            description=product.description,
            price=product.price,
            ingredients=product.ingredients,
            image_url=product.image_url,
            is_active=product.is_active,
        )

    async def get(self) -> list[Product]:
        stmt = select(models.Product)
        products = await self._session.scalars(stmt)

        return [
            Product(
                name=product.name,
                description=product.description,
                price=product.price,
                ingredients=product.ingredients,
                image_url=product.image_url,
                is_active=product.is_active,
            )
            for product in products
        ]
