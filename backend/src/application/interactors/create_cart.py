from src.application import interfaces
from src.application.dto import NewCart
from src.domain.entities import Cart, CartItem


class NewCartInteractor:
    def __init__(
        self,
        trx_manager: interfaces.TransactionManagerAsync,
        cart_saver: interfaces.CartSaver,
    ) -> None:
        self._trx_manager = trx_manager
        self._saver = cart_saver

    async def __call__(self, dto: NewCart) -> Cart:
        new_cart = Cart(
            user_id=dto.user_id,
            cart_items=[CartItem(product_id=Cart.cart_items[-1].product_id)],
        )
        await self._saver.save(new_cart)
        await self._trx_manager.commit()
        return new_cart
