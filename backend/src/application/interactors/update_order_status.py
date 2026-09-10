from src.application import interfaces
from src.domain.entities import Order
from src.infrastructure.exceptions import OrderStatusNotChangedError


class UpdateOrderStatusInteractor:
    def __init__(
        self,
        updater: interfaces.OrderStatusUpdater,
        reader: interfaces.OrderReader,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._updater = updater
        self._reader = reader
        self._trx_manager = trx_manager

    async def __call__(self, order_id: int) -> Order | None:
        order = await self._reader.get_by_id(order_id)

        if order:
            current_status = order.status
            new_status = Order.update_status(current_status)

            if current_status == new_status:
                raise OrderStatusNotChangedError(order_id, current_status)
        else:
            return None

        updated_order = await self._updater.update_status(order_id)
        await self._trx_manager.commit()
        return updated_order
