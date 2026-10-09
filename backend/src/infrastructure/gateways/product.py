from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces import ProductReader, ProductSaver
from src.domain.entities import Product
from src.infrastructure import models


class ProductGateway(ProductReader, ProductSaver):
    def __init__(self, session: AsyncSession):
        self._session = session

    @staticmethod
    def _to_domain(product: models.Product) -> Product:
        return Product(
            id=product.id,
            name=product.name,
            description=product.description,
            price=product.price,
            ingredients=product.ingredients,
            image_url=product.image_url,
            weight=product.weight,
            macros=product.macros or {},
        )

    async def get_by_id(self, product_id: int) -> Product | None:
        stmt = select(models.Product).where(models.Product.id == product_id)
        result = await self._session.execute(stmt)
        product = result.scalars().first()

        if not product:
            return None

        return self._to_domain(product)

    async def get(self) -> list[Product]:
        stmt = select(models.Product).order_by(models.Product.name)
        products = await self._session.scalars(stmt)

        return [self._to_domain(product) for product in products]

    async def save(self, product: Product) -> Product:
        new_product = models.Product(
            name=product.name,
            description=product.description,
            price=product.price,
            ingredients=product.ingredients,
            weight=product.weight,
            macros=product.macros,
            image_url=product.image_url,
        )
        self._session.add(new_product)
        await self._session.flush()
        return self._to_domain(new_product)

    async def update(self, product: Product) -> Product | None:
        stmt = select(models.Product).where(models.Product.id == product.id)

        result = await self._session.execute(stmt)
        product_to_update = result.scalars().first()

        if not product_to_update:
            return None

        product_to_update.name = product.name
        product_to_update.description = product.description
        product_to_update.price = product.price
        product_to_update.ingredients = product.ingredients
        product_to_update.weight = product.weight
        product_to_update.macros = product.macros
        product_to_update.image_url = product.image_url or product_to_update.image_url

        updated_product = models.Product(
            name=product.name,
            description=product.description,
            price=product.price,
            ingredients=product.ingredients,
            weight=product.weight,
            macros=product.macros,
            image_url=product.image_url,
        )
        
        await self._session.flush()
        return self._to_domain(updated_product)
