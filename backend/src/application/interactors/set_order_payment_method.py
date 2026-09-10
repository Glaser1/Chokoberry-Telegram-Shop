from src.application import interfaces
from src.domain import OrderStatus, PaymentMethod
from src.domain.entities import Order
from src.infrastructure.exceptions import (
    OrderAccessDeniedError,
    OrderPaymentMethodChangeForbiddenError,
)


class SetOrderPaymentMethodInteractor:
    def __init__(
        self,
        reader: interfaces.OrderReader,
        setter: interfaces.OrderPaymentMethodSetter,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._reader = reader
        self._setter = setter
        self._trx_manager = trx_manager

    async def __call__(
        self, order_id: int, user_id: int, payment_method: PaymentMethod
    ) -> Order | None:
        order = await self._reader.get_by_id(order_id)

        if order is None:
            return None

        if order.user_id != user_id:
            raise OrderAccessDeniedError(order_id)

        if order.status in {OrderStatus.COMPLETED, OrderStatus.CANCELLED}:
            raise OrderPaymentMethodChangeForbiddenError(order_id)

        updated_order = await self._setter.set_payment_method(order_id, payment_method)
        await self._trx_manager.commit()
        return updated_order
