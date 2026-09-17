from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.application.interfaces import (
    OrderPaymentMethodSetter,
    OrderReader,
    OrderSaver,
    OrdersReader,
    OrderStatusSetter,
)
from src.domain.entities import Order, OrderItem, OrderStatus, PaymentMethod
from src.infrastructure import models


class OrderGateway(OrderReader, OrdersReader, OrderSaver, OrderStatusSetter, OrderPaymentMethodSetter):
    def __init__(self, session: AsyncSession):
        self._session: AsyncSession = session

    @staticmethod
    def _to_domain(order: models.Order) -> Order:
        return Order(
            id=order.id,
            order_number=order.order_number,
            username=order.username,
            created_at=order.created_at,
            updated_at=order.updated_at,
            customer_name=order.customer_name,
            customer_phone=order.customer_phone,
            customer_snapshot_user_id=order.customer_snapshot_user_id,
            address=order.address,
            comment=order.comment,
            status=order.status,
            payment_method=order.payment_method,
            user_id=order.user_id,
            items=[
                OrderItem(
                    order_id=item.order_id,
                    unit_price=item.unit_price,
                    product_id=item.product_id,
                    amount=item.amount,
                    product_name=item.product_name,
                )
                for item in order.order_items
            ],
        )

    async def get_by_order_id(self, order_id: int) -> models.Order | None:
        stmt = select(models.Order).options(selectinload(models.Order.order_items)).where(models.Order.id == order_id)
        result = await self._session.execute(stmt)
        order = result.scalars().first()
        return order

    async def get_by_customer_snapshot_user_id(self, customer_snapshot_user_id: int) -> Order | None:
        stmt = (
            select(models.Order)
            .options(selectinload(models.Order.order_items))
            .where(models.Order.customer_snapshot_user_id == customer_snapshot_user_id)
            .order_by(models.Order.created_at.desc())
        )
        result = await self._session.execute(stmt)
        order = result.scalars().first()

        if not order:
            return None

        return self._to_domain(order)

    async def get_by_id(self, order_id: int) -> Order | None:
        order = await self.get_by_order_id(order_id)

        if not order:
            return None

        return self._to_domain(order)

    async def save(self, order: Order) -> Order:
        new_order = models.Order(
            total_price=order.total_price,
            username=order.username,
            user_id=order.user_id,
            customer_snapshot_user_id=order.customer_snapshot_user_id,
            customer_name=order.customer_name,
            customer_phone=order.customer_phone,
            address=order.address,
            comment=order.comment,
            payment_method=order.payment_method,
        )
        new_order.order_items = [
            models.OrderItem(
                product_id=item.product_id,
                unit_price=item.unit_price,
                product_name=item.product_name,
                amount=item.amount,
            )
            for item in order.items
        ]
        self._session.add(new_order)
        await self._session.flush()
        return self._to_domain(new_order)

    async def update_status(self, order_id: int) -> Order | None:
        order_to_update = await self.get_by_order_id(order_id)

        if order_to_update is None:
            return None
        new_status = Order.update_status(order_to_update.status)
        order_to_update.status = new_status
        await self._session.flush()
        return self._to_domain(order_to_update)

    async def set_status(self, order_id: int, status: OrderStatus) -> Order | None:
        order_to_update: models.Order | None = await self.get_by_order_id(order_id)

        if order_to_update is None:
            return None

        order_to_update.status = status
        await self._session.flush()
        return self._to_domain(order_to_update)

    async def set_payment_method(self, order_id: int, payment_method: PaymentMethod) -> Order | None:
        order_to_update = await self.get_by_order_id(order_id)

        if order_to_update is None:
            return None

        order_to_update.payment_method = payment_method
        await self._session.flush()
        return self._to_domain(order_to_update)

    async def get_orders(self, status: OrderStatus | None) -> list[Order]:
        stmt = (
            select(models.Order)
            .options(selectinload(models.Order.order_items))
            .order_by(models.Order.created_at.desc())
        )

        if status is not None:
            stmt = stmt.where(models.Order.status == status)

        result = await self._session.execute(stmt)
        orders = result.scalars().all()
        return [self._to_domain(order) for order in orders]

    async def delete(
        self,
        order_id: int,
    ) -> None:
        stmt = select(models.Order).where(models.Order.id == order_id)
        result = await self._session.execute(stmt)
        order_obj = result.scalars().first()

        if not order_obj:
            return None

        await self._session.delete(order_obj)
