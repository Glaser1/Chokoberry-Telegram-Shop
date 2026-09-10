from src.application import interfaces
from src.domain.entities import Product


class GetProductInteractor:
    def __init__(
        self,
        reader: interfaces.ProductReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, product_id: int) -> Product | None:
        product = await self._reader.get_by_id(product_id)
        if product is None:
            return None
        return product
