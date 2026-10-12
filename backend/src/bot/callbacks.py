from aiogram.filters.callback_data import CallbackData


class OrderActionCallback(CallbackData, prefix="prod"):
    action: str
    order_id: int
    status: str | None = None
    page: int = 0
    list_status: str | None = None


class OrderListCallback(CallbackData, prefix="orders"):
    action: str
    status: str | None = None
    page: int = 0


class ProductsListCallback(CallbackData, prefix="products"):
    action: str
    page: int = 0


class UpdateProductCallback(CallbackData, prefix="prod"):
    id: int | None
    action: str


class CategorySelectCallback(CallbackData, prefix="category"):
    category_id: int
    category_title: str
    action: str