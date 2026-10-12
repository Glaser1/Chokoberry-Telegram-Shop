from abc import abstractmethod
from typing import Protocol

from src.domain.entities import (
    Cart,
    CartDelete,
    CartItemDelete,
    Order,
    OrderStatus,
    PaymentMethod,
    Product,
    TgUser,
    UploadedImage,
    Category,
)


class TransactionManagerAsync(Protocol):
    async def commit(self) -> None: ...


class CartReader(Protocol):
    @abstractmethod
    async def get(self, user_id: int) -> Cart | None: ...


class CartSaver(Protocol):
    @abstractmethod
    async def save(self, cart: Cart) -> Cart: ...


class CartUpdater(Protocol):
    @abstractmethod
    async def update(
        self,
        cart: Cart,
    ) -> Cart | None: ...


class CartDeleter(Protocol):
    @abstractmethod
    async def delete(self, delete_cart_command: CartDelete) -> None: ...


class CartItemDeleter(Protocol):
    @abstractmethod
    async def delete_item_from_cart(self, delete_cart_item_command: CartItemDelete) -> Cart | None: ...


class ProductsReader(Protocol):
    @abstractmethod
    async def get(self) -> list[Product]: ...


class ProductReader(Protocol):
    @abstractmethod
    async def get_by_id(self, product_id: int) -> Product | None: ...


class ProductUpdater(Protocol):
    @abstractmethod
    async def update(self, product: Product) -> Product | None: ...


class UserSaver(Protocol):
    @abstractmethod
    async def save(self, user: TgUser) -> None: ...


class UserReader(Protocol):
    @abstractmethod
    async def get_by_id(self, user_id: int) -> TgUser | None: ...


class UserUpdater(Protocol):
    @abstractmethod
    async def update(self, user: TgUser) -> None: ...


class OrderReader(Protocol):
    @abstractmethod
    async def get_by_id(self, order_id: int) -> Order | None: ...

    @abstractmethod
    async def get_by_customer_snapshot_user_id(self, customer_snapshot_user_id: int) -> Order | None: ...


class OrdersReader(Protocol):
    @abstractmethod
    async def get_orders(self, status: OrderStatus | None) -> list[Order]: ...


class OrderSaver(Protocol):
    @abstractmethod
    async def save(self, order: Order) -> Order: ...


class OrderDeleter(Protocol):
    @abstractmethod
    async def delete(self, order_id: int) -> None: ...


class OrderStatusSetter(Protocol):
    @abstractmethod
    async def set_status(self, order_id: int, status: OrderStatus) -> Order | None: ...


class OrderPaymentMethodSetter(Protocol):
    @abstractmethod
    async def set_payment_method(self, order_id: int, payment_method: PaymentMethod) -> Order | None: ...


class OrderStatusUpdater(Protocol):
    @abstractmethod
    async def update_status(self, order_id: int) -> Order | None: ...


class ProductSaver(Protocol):
    @abstractmethod
    async def save(self, product: Product) -> Product: ...


class S3ImageSaver(Protocol):
    @abstractmethod
    async def save(self, image: UploadedImage) -> str: ...


class OrderCreatedNotifier(Protocol):
    @abstractmethod
    async def notify(self, order: Order) -> None: ...


class CategorySaver(Protocol):
    @abstractmethod
    async def save(self, category: Category) -> Category: ...


class CategoriesReader(Protocol):
    @abstractmethod
    async def get(self) -> list[Category]: ...
