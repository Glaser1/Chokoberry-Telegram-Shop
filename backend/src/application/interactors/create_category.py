from src.application import interfaces
from src.application.dto import NewCategory
from src.domain.entities import Category


class CreateCategoryInteractor:
    def __init__(
        self,
        trx_manager: interfaces.TransactionManagerAsync,
        category_saver: interfaces.CategorySaver,
    ):
        self._category_saver = category_saver
        self._trx_manager = trx_manager

    async def __call__(self, dto: NewCategory) -> Category:
        new_product = Category(title=dto.title)

        saved_catetory = await self._category_saver.save(new_product)
        await self._trx_manager.commit()

        return Category(
            title=saved_catetory.title,
        )
