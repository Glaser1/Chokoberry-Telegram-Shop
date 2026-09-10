from src.application import interfaces
from src.domain.entities import Order


class GetOrderByIdInteractor:
    def __init__(
        self,
        reader: interfaces.OrderReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, order_id: int) -> Order | None:
        return await self._reader.get_by_id(order_id)
