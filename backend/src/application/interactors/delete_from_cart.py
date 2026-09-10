from src.application import interfaces
from src.application.dto import DeleteCartItemCommand
from src.domain.entities import Cart, CartItemDelete


class DeleteCartItemInteractor:
    def __init__(
        self,
        deleter: interfaces.CartItemDeleter,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._item_deleter = deleter
        self._trx_manager = trx_manager

    async def __call__(
        self,
        command: DeleteCartItemCommand,
    ) -> Cart | None:
        delete_cart_item_command = CartItemDelete(
            cart_id=command.cart_id,
            product_id=command.product_id,
            amount=command.amount,
        )
        cart = await self._item_deleter.delete_item_from_cart(delete_cart_item_command)
        await self._trx_manager.commit()
        return cart
