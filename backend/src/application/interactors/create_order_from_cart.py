from src.application import interfaces
from src.application.dto import CreateOrderCommand
from src.domain.entities import CartDelete, Order, OrderItem
from src.infrastructure.exceptions import CartNotFoundError, ProductNotFoundError


class CreateOrderFromCartInteractor:
    def __init__(
        self,
        cart_reader: interfaces.CartReader,
        cart_deleter: interfaces.CartDeleter,
        product_reader: interfaces.ProductReader,
        order_saver: interfaces.OrderSaver,
        trx_manager: interfaces.TransactionManagerAsync,
        order_created_notifier: interfaces.OrderCreatedNotifier,
    ):
        self._cart_reader = cart_reader
        self._cart_deleter = cart_deleter
        self._order_saver = order_saver
        self._trx_manager = trx_manager
        self._product_reader = product_reader
        self._order_created_notifier = order_created_notifier

    async def __call__(self, command: CreateOrderCommand) -> Order | None:
        cart = await self._cart_reader.get(user_id=command.user_id)

        if cart is None or cart.id is None or not cart.items:
            raise CartNotFoundError(command.user_id)

        order_items: list[OrderItem] = []

        for cart_item in cart.items:
            product = await self._product_reader.get_by_id(cart_item.product_id)

            if product is None:
                raise ProductNotFoundError(cart_item.product_id)
            else:
                order_items.append(
                    OrderItem(
                        product_id=product.id,
                        unit_price=product.price,
                        product_name=product.name,
                        amount=cart_item.amount,
                    )
                )

        order = Order(
            user_id=command.user_id,
            username=command.username,
            address=command.address,
            comment=command.comment,
            items=order_items,
            customer_snapshot_user_id=command.customer_snapshot_user_id,
            customer_name=command.customer_name,
            customer_phone=command.customer_phone,
            payment_method=command.payment_method,
        )

        saved_order = await self._order_saver.save(order)
        await self._cart_deleter.delete(CartDelete(cart_id=cart.id))
        await self._trx_manager.commit()

        await self._order_created_notifier.notify(saved_order)
        return saved_order
