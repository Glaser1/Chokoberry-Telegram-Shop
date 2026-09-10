from src.application import interfaces
from src.domain import OrderStatus
from src.domain.entities import Order
from src.infrastructure.exceptions import OrderStatusNotChangedError


class SetOrderStatusInteractor:
    def __init__(
        self,
        setter: interfaces.OrderStatusSetter,
        reader: interfaces.OrderReader,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._setter = setter
        self._reader = reader
        self._trx_manager = trx_manager

    async def __call__(self, order_id: int, status: OrderStatus) -> Order | None:
        order = await self._reader.get_by_id(order_id)
        if order and order.status == status:
            raise OrderStatusNotChangedError(order_id, status)

        updated_order = await self._setter.set_status(order_id, status)
        await self._trx_manager.commit()
        return updated_order
