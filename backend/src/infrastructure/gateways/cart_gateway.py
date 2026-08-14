from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.application.interfaces import CartReader, CartSaver, CartUpdater
from src.domain.entities import Cart, CartItem, CartWithId
from src.infrastructure import models


class CartGateway(CartReader, CartSaver, CartUpdater):
    def __init__(self, session: AsyncSession):
        self._session: AsyncSession = session

        async def get_object_by_id(self, user_id) -> CartWithId | None:
            stmt = (
                select(models.Cart).options(selectinload(models.Cart.cart_items)).where(models.Cart.user_id == user_id)
            )
            result = await self._session.execute(stmt)
            cart = result.scalars().first()

            if not cart:
                return None

            return CartWithId(
                id=cart.id,
                user_id=cart.user_id,
                cart_items=[
                    CartItem(cart_id=cart.id, product_id=item.id, amount=item.amount) for item in cart.cart_items
                ],
            )

        async def get(self, user_id: int) -> CartWithId | None:
            cart = await self.get_object_by_id(user_id)
            return cart

        async def save(self, cart: Cart) -> None:
            new_cart = models.Cart(**cart.model_dump())
            self._session.add(new_cart)

        async def update(self, cart: CartWithId, item_id: int) -> None:
            stmt = (
                select(models.CartItem)
                .where(models.CartItem.cart_id == cart.id)
                .where(models.CartItem.product_id == item_id)
            )

            result = await self._session.execute(stmt)
            cart_item_obj = result.scalars.first()

            if not cart_item_obj:
                new_cart_item = models.CartItem(cart_id=cart.id, product_id=item_id)
                self._session.add(new_cart_item)
            else:
                cart_item_obj.amount += 1

        async def delete_item_from_cart(self, cart: CartWithId, item_id: int) -> None:
            stmt = (
                select(models.CartItem)
                .where(models.CartItem.product_id == item_id)
                .where(models.CartItem.cart_id == cart.id)
            )
            result = await self._session.exec(stmt)
            cart_item_obj = result.scalars.first()

            if not cart_item_obj:
                return None

            self._session.delete(cart_item_obj)

        async def delete(self, cart: CartWithId) -> None:
            stmt = select(models.Cart).where(models.Cart.id == cart.id)
            result = await self._session.exec(stmt)
            cart_obj = result.scalars.first()

            if not cart_obj:
                return None

            self._session.delete(cart_obj)
