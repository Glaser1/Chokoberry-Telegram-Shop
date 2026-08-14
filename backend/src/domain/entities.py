# from dataclasses import dataclass
from pydantic import BaseModel


class Product(BaseModel):
    name: str
    description: str
    price: int
    ingredients: str
    image_url: str | None = None
    is_active: bool = True


# class Ingredient(BaseModel):
#     name: str
#     products: list[str]


# class ProductIngredientLink(BaseModel):
#     ingredient_id: int
#     product_id: int


class OrderItem(BaseModel):
    order_id: int
    product_id: int
    unit_price: int
    product_name: str
    amount: int = 1


class Order(BaseModel):
    order_number: str
    total_price: int
    order_items: list[OrderItem]
    user_id: int | None = None
    customer_tg_user_id: int = 0
    customer_name: str = ""
    customer_phone: str = ""
    created_at: str = ""
    updated_at: str = ""
    status: str = "NEW"
    address: str | None = None
    comment: str | None = None


class CartItem(BaseModel):
    cart_id: int
    product_id: int
    amount: int = 1


class CartBase(BaseModel):
    user_id: int
    cart_items: list[CartItem]


class CartWithId(CartBase):
    id: int


class Cart(CartBase):
    pass


class TgUser(BaseModel):
    tg_user_id: int
    username: str | None = None
    phone: str | None = None
