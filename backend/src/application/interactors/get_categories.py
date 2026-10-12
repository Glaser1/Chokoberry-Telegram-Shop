from src.application import interfaces
from src.domain.entities import Category


class GetCategoriesInteractor:
    def __init__(
        self,
        reader: interfaces.CategoriesReader,
    ) -> None:
        self._reader = reader

    async def __call__(self) -> list[Category]:
        return await self._reader.get()
