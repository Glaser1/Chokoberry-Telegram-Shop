from src.application import interfaces
from src.domain.entities import CartWithId, Cart, CartItem
from src.application.dto import CartWithIdDTO


class DeleteCartInteractor:
    def __init__(
        self,
        deleter: interfaces.CartDeleter,
    ) -> None:
        self._cart_deleter = deleter

    async def __call__(
        self,
        dto: CartWithIdDTO,
    ) -> Cart | None:

        cart_to_delete = CartWithId(
            id=dto.id,
            user_id=dto.user_id,
            cart_items=[
                CartItem(cart_id=dto.id, product_id=item.product_id, amount=item.amount) for item in dto.cart_items
            ],
        )
        return await self._cart_deleter.delete(cart_to_delete)
