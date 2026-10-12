from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any, BinaryIO


@dataclass(slots=True)
class Product:
    name: str
    description: str
    price: int
    ingredients: str
    weight: str
    macros: dict[str, Any]
    category_title: str | None = None
    category_id: int | None = None
    image_url: str | None = None
    id: int | None = None


@dataclass(slots=True)
class UploadedImage:
    file: BinaryIO
    filename: str
    content_type: str | None = None


@dataclass(slots=True)
class OrderItem:
    product_id: int
    unit_price: int
    product_name: str
    amount: int = 1
    order_id: int | None = None


class OrderStatus(StrEnum):
    NEW = "new"
    DELIVERING = "delivering"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PaymentMethod(StrEnum):
    CASH = "cash"
    BANK_TRANSFER = "bank_transfer"


@dataclass(slots=True)
class Order:
    total_price: int = field(init=False)
    customer_name: str
    customer_phone: str
    items: list[OrderItem]
    payment_method: PaymentMethod
    username: str | None = None
    order_number: str | None = None
    user_id: int | None = None
    customer_snapshot_user_id: int = 0
    status: OrderStatus = OrderStatus.NEW
    id: int | None = None
    address: str | None = None
    comment: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    _next_status_rules = {
        OrderStatus.NEW: OrderStatus.DELIVERING,
        OrderStatus.DELIVERING: OrderStatus.COMPLETED,
    }

    def __post_init__(self):
        self.total_price = sum((item.unit_price * item.amount) for item in self.items)

    @classmethod
    def update_status(cls, status):
        return cls._next_status_rules.get(status, status)


@dataclass(slots=True)
class CartItem:
    product_id: int
    amount: int = 1


@dataclass(slots=True)
class Cart:
    user_id: int
    items: list[CartItem]
    id: int | None = None

    def add_item(self, product_id: int, amount: int = 1):
        if amount < 1:
            raise ValueError("amount must be positive")

        for item in self.items:
            if item.product_id == product_id:
                item.amount += amount
                return

        self.items.append(CartItem(product_id=product_id, amount=amount))


@dataclass(slots=True)
class CartDelete:
    cart_id: int


@dataclass(slots=True)
class CartItemDelete:
    cart_id: int
    product_id: int
    amount: int = 1


@dataclass(slots=True)
class TgUser:
    tg_user_id: int
    username: str | None = None
    phone: str | None = None
    id: int | None = None


@dataclass(slots=True)
class Category:
    title: str
    id: int | None = None
