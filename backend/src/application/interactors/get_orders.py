from src.application import interfaces
from src.domain.entities import Order, OrderStatus


class GetOrdersInteractor:
    def __init__(
        self,
        reader: interfaces.OrdersReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, status: OrderStatus | None = None) -> list[Order]:
        return await self._reader.get_orders(status)
