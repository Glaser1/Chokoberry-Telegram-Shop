from src.application import interfaces
from src.application.dto import CancelOrderCommand
from src.domain.entities import OrderStatus
from src.infrastructure.exceptions import (
    OrderAccessDeniedError,
    OrderCancellationForbiddenError,
    OrderNotFoundError,
)


class CancelPendingOrderInteractor:
    def __init__(
        self,
        deleter: interfaces.OrderDeleter,
        reader: interfaces.OrderReader,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._deleter = deleter
        self._reader = reader
        self._trx_manager = trx_manager

    async def __call__(self, command: CancelOrderCommand) -> None:
        order = await self._reader.get_by_id(command.order_id)

        if order is None:
            raise OrderNotFoundError(command.order_id)

        if order.customer_snapshot_user_id != command.tg_user_id:
            raise OrderAccessDeniedError(command.order_id)

        if order.status != OrderStatus.NEW:
            raise OrderCancellationForbiddenError(command.order_id)

        await self._deleter.delete(command.order_id)
        await self._trx_manager.commit()
