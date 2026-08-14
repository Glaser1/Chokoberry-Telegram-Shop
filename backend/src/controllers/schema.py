from pydantic import BaseModel, ConfigDict, Field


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

    name: str = Field(max_length=80)
    description: str = Field(max_length=255)
    price: int = Field(gt=0)
    ingredients: str = Field(max_length=255)
    image_url: str | None = Field(default=None, max_length=512)
    is_active: bool = True


class CartItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: int
    amount: int = 1


class CartRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    cart_items: list[CartItem]
