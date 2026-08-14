from abc import abstractmethod
from typing import Protocol

from src.domain.entities import Product, TgUser, Cart, CartWithId


class CartsReader(Protocol):
    @abstractmethod
    async def get(self) -> list[Cart]: ...


class CartReader(Protocol):
    @abstractmethod
    async def get(self, cart_id: int) -> CartWithId | None: ...


class CartSaver(Protocol):
    @abstractmethod
    async def save(self, cart: Cart) -> None: ...


class CartUpdater(Protocol):
    @abstractmethod
    async def update(
        self,
        cart: CartWithId,
        product_id: int,
    ) -> None: ...


class CartDeleter(Protocol):
    @abstractmethod
    async def delete(self, cart: CartWithId) -> None: ...


class CartItemDeleter(Protocol):
    @abstractmethod
    async def delete_item_from_cart(self, cart: CartWithId, item_id: int) -> None: ...


class ProductsReader(Protocol):
    @abstractmethod
    async def get(self) -> list[Product] | None: ...


class ProductReader(Protocol):
    @abstractmethod
    async def get_by_id(self, product_id: int) -> Product | None: ...


class UserSaver(Protocol):
    @abstractmethod
    async def save(self, user: TgUser) -> None: ...


class UserReader(Protocol):
    @abstractmethod
    async def get_by_id(self, user_id: int) -> TgUser | None: ...


class UserUpdater(Protocol):
    @abstractmethod
    async def update(self, user: TgUser, username: str) -> None: ...


class DBSessionAsync(Protocol):
    @abstractmethod
    async def commit(self) -> None: ...

    @abstractmethod
    async def rollback(self) -> None: ...

    @abstractmethod
    async def add(self) -> None: ...

    @abstractmethod
    async def refresh(self) -> None: ...

    # @abstractmethod
    # async def flush(self) -> None: ...


class TransactionManagerAsync(Protocol):
    async def commit(self) -> None: ...
