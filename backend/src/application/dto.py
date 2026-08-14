from dataclasses import dataclass


@dataclass(slots=True)
class NewProduct:
    name: str
    description: str
    price: int
    ingredients: str
    image_url: str | None = None


# @dataclass(slots=True)
# class NewIngredient:
#     name: str
#     products: list[str]


# @dataclass(slots=True)
# class NewProductIngredientLink:
#     ingredient_id: int
#     product_id: int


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
    customer_tg_user_id: int = 0
    customer_name: str = ""
    customer_phone: str = ""
    created_at: str = ""
    updated_at: str = ""
    status: str = "NEW"
    address: str | None = None
    comment: str | None = None


@dataclass(slots=True)
class NewCartItem:
    product_id: int
    amount: int = 1


@dataclass(slots=True)
class BaseCart:
    user_id: int
    cart_items: list[NewCartItem]


@dataclass(slots=True)
class NewCart(BaseCart):
    pass


@dataclass(slots=True)
class CartWithIdDTO(BaseCart):
    id: int


@dataclass(slots=True)
class UpdateCart(CartWithIdDTO):
    pass


@dataclass(slots=True)
class NewTgUser:
    tg_user_id: int
    username: str | None = None
    phone: str | None = None


@dataclass(slots=True)
class NewWebAppUser:
    id: int
    username: str
