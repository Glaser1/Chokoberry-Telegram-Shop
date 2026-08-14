from src.application import interfaces
from src.application.dto import UpdateCart
from src.domain.entities import CartItem, CartWithId


class UpdateCartInteractor:
    def __init__(
        self,
        updater: interfaces.CartUpdater,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._updater = updater
        self._trx_manager = trx_manager

    async def __call__(self, dto: UpdateCart, item_id: int) -> CartWithId:
        cart_to_update = CartWithId(
            id=dto.id,
            user_id=dto.user_id,
            cart_items=[
                CartItem(cart_id=dto.id, product_id=item.product_id, amount=item.amount) for item in dto.cart_items
            ],
        )
        await self._updater.update(cart_to_update, item_id)
        await self._trx_manager.commit()
        return cart_to_update
