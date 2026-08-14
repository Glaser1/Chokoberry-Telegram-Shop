from src.application import interfaces
from src.domain.entities import Cart, CartWithId, CartItem
from src.application.dto import CartWithIdDTO


class DeleteCartItemInteractor:
    def __init__(
        self,
        deleter: interfaces.CartItemDeleter,
    ) -> None:
        self._item_deleter = deleter

    async def __call__(self, dto: CartWithIdDTO, item_id: int) -> Cart | None:
        cart_to_delete_from = CartWithId(
            id=dto.id,
            user_id=dto.user_id,
            cart_items=[
                CartItem(cart_id=dto.id, product_id=item.product_id, amount=item.amount) for item in dto.cart_items
            ],
        )
        return await self._item_deleter.delete_item_from_cart(cart_to_delete_from, item_id)
