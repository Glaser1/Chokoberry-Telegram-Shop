from src.application import interfaces
from src.domain.entities import Product


class GetProductsInteractor:
    def __init__(
        self,
        reader: interfaces.ProductsReader,
    ) -> None:
        self._reader = reader

    async def __call__(self) -> list[Product] | None:
        return await self._reader.get()
