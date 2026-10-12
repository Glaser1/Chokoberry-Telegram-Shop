from dataclasses import dataclass
from typing import Any, BinaryIO

from src.domain import PaymentMethod


@dataclass(slots=True)
class NewOrderItem:
    order_id: int
    product_id: int | None
    unit_price: int
    product_name: str
    amount: int = 1


@dataclass(slots=True)
class NewOrder:
    order_number: str
    total_price: int
    order_items: list[NewOrderItem]
    user_id: int | None = None
    customer_snapshot_user_id: int = 0
    customer_name: str = ""
    customer_phone: str = ""
    created_at: str = ""
    updated_at: str = ""
    status: str = "NEW"
    address: str | None = None
    comment: str | None = None


@dataclass(slots=True)
class CancelOrderCommand:
    order_id: int
    tg_user_id: int


@dataclass(slots=True)
class CartItem:
    product_id: int
    amount: int = 1


@dataclass(slots=True)
class TelegramAuthDTO:
    tg_user_id: int
    username: str | None = None


@dataclass(slots=True)
class AddCartItemCommand:
    user_id: int
    product_id: int
    amount: int = 1


@dataclass(slots=True)
class DeleteCartCommand:
    cart_id: int


@dataclass(slots=True)
class DeleteCartItemCommand:
    cart_id: int
    product_id: int
    amount: int = 1


@dataclass(slots=True)
class CreateOrderCommand:
    user_id: int
    customer_snapshot_user_id: int
    customer_name: str
    customer_phone: str
    address: str
    payment_method: PaymentMethod
    username: str | None = None
    comment: str | None = None


@dataclass(slots=True)
class UploadedImage:
    file: BinaryIO
    filename: str
    content_type: str | None = None


@dataclass(slots=True)
class CreateProduct:
    name: str
    description: str
    price: int
    ingredients: str
    weight: str
    macros: dict[str, Any]
    category_id: int
    image: UploadedImage | None = None


@dataclass(slots=True)
class UpdateProduct:
    product_id: int | None = None
    name: str | None = None
    description: str | None = None
    price: int | None = None
    ingredients: str | None = None
    weight: str | None = None
    macros: dict[str, Any] | None = None
    category_id: int | None = None
    image: UploadedImage | None = None


@dataclass(slots=True)
class NewCategory:
    title: str
