from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.application.interfaces import (
    CartDeleter,
    CartItemDeleter,
    CartReader,
    CartSaver,
    CartUpdater,
)
from src.domain.entities import Cart, CartDelete, CartItem, CartItemDelete
from src.infrastructure import models


class CartGateway(CartReader, CartSaver, CartUpdater, CartDeleter, CartItemDeleter):
    def __init__(self, session: AsyncSession):
        self._session: AsyncSession = session

    @staticmethod
    def _to_domain(cart: models.Cart) -> Cart:
        return Cart(
            id=cart.id,
            user_id=cart.user_id,
            items=[
                CartItem(product_id=item.product_id, amount=item.amount)
                for item in cart.cart_items
            ],
        )

    async def get(self, user_id: int) -> Cart | None:
        stmt = (
            select(models.Cart)
            .options(selectinload(models.Cart.cart_items))
            .where(models.Cart.user_id == user_id)
        )
        result = await self._session.execute(stmt)
        cart = result.scalars().first()

        if not cart:
            return None

        return self._to_domain(cart)

    async def save(self, cart: Cart) -> Cart:
        new_cart = models.Cart(user_id=cart.user_id)
        new_cart.cart_items = [
            models.CartItem(product_id=item.product_id, amount=item.amount)
            for item in cart.items
        ]
        self._session.add(new_cart)
        await self._session.flush()
        return self._to_domain(new_cart)

    async def update(self, cart: Cart) -> Cart | None:
        if cart.id is None:
            return None

        stmt = (
            select(models.Cart)
            .where(models.Cart.id == cart.id)
            .options(selectinload(models.Cart.cart_items))
        )
        result = await self._session.execute(stmt)
        cart_obj = result.scalars().first()

        if not cart_obj:
            return None

        existing_cart_items_by_product_id = {
            item.product_id: item for item in cart_obj.cart_items
        }

        for item in cart.items:
            existing_item = existing_cart_items_by_product_id.get(item.product_id)

            if existing_item is None:
                cart_obj.cart_items.append(
                    models.CartItem(
                        product_id=item.product_id,
                        amount=item.amount,
                    )
                )
            else:
                existing_item.amount = item.amount

        await self._session.flush()

        return self._to_domain(cart_obj)

    async def delete_item_from_cart(
        self, delete_cart_item_command: CartItemDelete
    ) -> Cart | None:
        stmt = (
            select(models.Cart)
            .where(models.Cart.id == delete_cart_item_command.cart_id)
            .options(selectinload(models.Cart.cart_items))
        )
        result = await self._session.execute(stmt)
        cart_obj = result.scalars().first()

        if cart_obj is None:
            return None

        item_to_delete = next(
            (
                item
                for item in cart_obj.cart_items
                if item.product_id == delete_cart_item_command.product_id
            ),
            None,
        )

        if item_to_delete is None:
            return self._to_domain(cart_obj)

        if delete_cart_item_command.amount < item_to_delete.amount:
            item_to_delete.amount -= delete_cart_item_command.amount
            await self._session.flush()
        elif delete_cart_item_command.amount >= item_to_delete.amount:
            cart_obj.cart_items.remove(item_to_delete)
            await self._session.flush()

        return self._to_domain(cart_obj)

    async def delete(self, delete_cart_command: CartDelete) -> None:
        stmt = select(models.Cart).where(models.Cart.id == delete_cart_command.cart_id)
        result = await self._session.execute(stmt)
        cart_obj = result.scalars().first()

        if not cart_obj:
            return None

        await self._session.delete(cart_obj)
