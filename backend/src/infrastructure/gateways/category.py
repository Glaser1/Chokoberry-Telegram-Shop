from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces import CategorySaver, CategoriesReader
from src.domain.entities import Category
from src.infrastructure import models


class CategoryGateway(CategorySaver, CategoriesReader):
    def __init__(self, session: AsyncSession):
        self._session = session

    @staticmethod
    def _to_domain(category: models.Category) -> Category:
        return Category(title=category.title, id=category.id)

    async def get(self) -> list[Category]:
        stmt = select(models.Category).order_by(models.Category.title)
        categories = await self._session.scalars(stmt)

        return [self._to_domain(category) for category in categories]

    async def save(self, category: Category) -> Category:
        new_category = models.Category(title=category.title)
        self._session.add(new_category)
        await self._session.flush()
        return self._to_domain(new_category)
