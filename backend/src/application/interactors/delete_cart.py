from src.application import interfaces
from src.application.dto import DeleteCartCommand
from src.domain.entities import CartDelete


class DeleteCartInteractor:
    def __init__(
        self,
        deleter: interfaces.CartDeleter,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._cart_deleter = deleter
        self._trx_manager = trx_manager

    async def __call__(
        self,
        command: DeleteCartCommand,
    ) -> None:

        cart_to_delete = CartDelete(cart_id=command.cart_id)
        await self._cart_deleter.delete(cart_to_delete)
        await self._trx_manager.commit()
