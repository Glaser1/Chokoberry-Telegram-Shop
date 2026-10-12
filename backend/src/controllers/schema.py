from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.domain.entities import OrderStatus, PaymentMethod
from src.infrastructure.exceptions import CustomPhoneNumberError
from src.infrastructure.utils import normalize_phone_number


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    tg_user_id: int | None = None
    username: str | None = None
    phone: str | None = None


class UserCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str | None = None


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str = Field(max_length=80)
    description: str = Field(max_length=255)
    price: int = Field(gt=0)
    ingredients: str = Field(max_length=255)
    image_url: str | None = Field(default=None, max_length=512)
    weight: str
    macros: dict[str, Any]
    category_title: str | None = None
    category_id: int | None = None

class CartItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    amount: int = 1


class CartRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    items: list[CartItem]


class CartItemRead(BaseModel):
    product_id: int
    amount: int


class ChangeCartItemRequest(BaseModel):
    product_id: int = Field(gt=0)
    amount: int = Field(default=1, gt=0)


class CreateOrderRequest(BaseModel):
    customer_phone: str
    address: str
    payment_method: PaymentMethod
    comment: str | None = None

    @field_validator("customer_phone", mode="before")
    @classmethod
    def validate_customer_phone(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Phone number must be string")

        try:
            return normalize_phone_number(value)
        except CustomPhoneNumberError as err:
            raise ValueError(err)


class SetOrderStatus(BaseModel):
    status: OrderStatus


class SetOrderPaymentMethod(BaseModel):
    payment_method: PaymentMethod


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    order_id: int
    product_id: int | None = None
    unit_price: int
    product_name: str
    amount: int


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    customer_snapshot_user_id: int
    created_at: datetime
    updated_at: datetime
    order_number: str
    total_price: int
    status: OrderStatus
    payment_method: PaymentMethod
    customer_phone: str
    customer_name: str
    address: str
    comment: str | None = None
    items: list[OrderItemRead]
