from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic.alias_generators import to_snake
from sqlalchemy import CheckConstraint, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    declared_attr,
    mapped_column,
    relationship,
)

from sqlalchemy import BigInteger

from src.domain import OrderStatus, PaymentMethod


class Base(DeclarativeBase):
    pass


class CustomBaseModel(Base):
    __abstract__ = True

    id: Mapped[int] = mapped_column(primary_key=True)

    @declared_attr.directive
    def __tablename__(cls) -> str:
        return f"{to_snake(cls.__name__)}s"


class TgUser(CustomBaseModel):
    tg_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(64))
    phone: Mapped[str | None] = mapped_column(String(32), unique=True)
    orders: Mapped[list[Order]] = relationship(back_populates="user")
    cart: Mapped[Cart | None] = relationship(back_populates="user")


class Product(CustomBaseModel):
    name: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    price: Mapped[int] = mapped_column(nullable=False)
    ingredients: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    weight: Mapped[str] = mapped_column(String(16), index=False, nullable=False)
    macros: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    image_url: Mapped[str] = mapped_column(String(512), nullable=False)
    order_items: Mapped[list[OrderItem]] = relationship(back_populates="product")
    cart_items: Mapped[list[CartItem]] = relationship(back_populates="product")
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"))
    category: Mapped[Category] = relationship(back_populates="products")

    __table_args__ = (CheckConstraint("price > 0", name="ck_products_price_positive"),)


class Category(CustomBaseModel):
    __tablename__ = "categories"

    title: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    products: Mapped[list[Product]] = relationship(back_populates="category", passive_deletes="all")


class Order(CustomBaseModel):
    order_number: Mapped[str] = mapped_column(
        String(32),
        unique=True,
        index=True,
        nullable=False,
        default=lambda: f"ORD-{uuid.uuid4().hex[:8].upper()}",
    )
    total_price: Mapped[int] = mapped_column(nullable=False)
    username: Mapped[str] = mapped_column(String(length=128), nullable=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("tg_users.id", ondelete="SET NULL"))
    tg_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True, nullable=False)
    customer_snapshot_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    customer_name: Mapped[str] = mapped_column(String(64), nullable=False)
    customer_phone: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.now, onupdate=datetime.now, nullable=False)
    status: Mapped[OrderStatus] = mapped_column(
        Enum(
            OrderStatus,
            name="orderstatus",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        default=OrderStatus.NEW,
        nullable=False,
    )
    address: Mapped[str | None] = mapped_column(String(150))
    comment: Mapped[str | None] = mapped_column(String(255))
    user: Mapped[TgUser | None] = relationship(back_populates="orders")
    order_items: Mapped[list[OrderItem]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    payment_method: Mapped[PaymentMethod] = mapped_column(
        Enum(
            PaymentMethod,
            name="payment_method",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        default=PaymentMethod.CASH,
        nullable=False,
    )

    __table_args__ = (CheckConstraint("total_price > 0", name="ck_orders_total_price_positive"),)


class OrderItem(CustomBaseModel):
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id", ondelete="SET NULL"))
    unit_price: Mapped[int] = mapped_column(nullable=False)
    product_name: Mapped[str] = mapped_column(String, nullable=False)
    amount: Mapped[int] = mapped_column(default=1, nullable=False)

    order: Mapped[Order] = relationship(back_populates="order_items")
    product: Mapped[Product | None] = relationship(back_populates="order_items")

    __table_args__ = (
        UniqueConstraint("order_id", "product_id", name="uq_order_item_order_product"),
        CheckConstraint("unit_price > 0", name="ck_order_items_unit_price_positive"),
        CheckConstraint("amount > 0", name="ck_order_items_amount_positive"),
    )


class Cart(CustomBaseModel):
    user_id: Mapped[int] = mapped_column(ForeignKey("tg_users.id", ondelete="CASCADE"), unique=True, nullable=False)
    user: Mapped[TgUser] = relationship(back_populates="cart")
    cart_items: Mapped[list[CartItem]] = relationship(
        back_populates="cart",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class CartItem(CustomBaseModel):
    cart_id: Mapped[int] = mapped_column(ForeignKey("carts.id", ondelete="CASCADE"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    amount: Mapped[int] = mapped_column(default=1, nullable=False)

    cart: Mapped[Cart] = relationship(back_populates="cart_items")
    product: Mapped[Product] = relationship(back_populates="cart_items")

    __table_args__ = (
        UniqueConstraint("cart_id", "product_id", name="uq_cart_item_cart_product"),
        CheckConstraint("amount > 0", name="ck_cart_items_amount_positive"),
    )
