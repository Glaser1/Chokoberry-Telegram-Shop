from src.application import interfaces
from src.application.dto import AddCartItemCommand
from src.domain.entities import Cart
from src.infrastructure.exceptions import ProductNotFoundError


class AddCartItemInteractor:
    def __init__(
        self,
        trx_manager: interfaces.TransactionManagerAsync,
        cart_reader: interfaces.CartReader,
        cart_saver: interfaces.CartSaver,
        cart_updater: interfaces.CartUpdater,
        product_reader: interfaces.ProductReader,
    ):
        self._cart_reader = cart_reader
        self._cart_saver = cart_saver
        self._cart_updater = cart_updater
        self._product_reader = product_reader
        self._trx_manager = trx_manager

    async def __call__(self, command: AddCartItemCommand) -> Cart:
        product = await self._product_reader.get_by_id(command.product_id)
        if product is None:
            raise ProductNotFoundError(command.product_id)

        cart = await self._cart_reader.get(command.user_id)

        if cart is None:
            cart = Cart(user_id=command.user_id, items=[])
            cart.add_item(command.product_id, command.amount)
            cart = await self._cart_saver.save(cart)
            await self._trx_manager.commit()
            return cart

        cart.add_item(product_id=command.product_id, amount=command.amount)
        updated_cart = await self._cart_updater.update(cart)
        await self._trx_manager.commit()

        return updated_cart if updated_cart is not None else cart
