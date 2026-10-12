from src.domain import OrderStatus, PaymentMethod

CANCEL_ORDER_CREATION_ACTION = "cancel_order_creation"
ORDER_LIST_ACTION = "get_filtered_orders"
GET_ORDER_ACTION = "get_order"
CANCEL_ORDER_ACTION = "cancel_order"
SET_ORDER_STATUS_ACTION = "set_order_status"

PRODUCTS_LIST_ACTION = "get_products"

ADVANCE_ORDER_STATUS_ACTION = "update_order_status"
CHOOSE_ORDER_STATUS_ACTION = "choose_order_status"

SHOW_ORDER_FILTERS_CALLBACK_DATA = "order_status_kb"
SHOW_PRODUCTS_CALLBACK_DATA = "products_kb"

CREATE_PRODUCT_ACTION = "create_product"
UPDATE_PRODUCT_ACTION = "update_product"
PRODUCT_LIST_ACTION = "get_products"
SKIP_UPDATE_STEP = "skip_step"
BACK_TO_MAIN_MENU = "main_menu"
PRODUCTS_LIST_ACTION = "get_products"

CHOOSE_CATEGORY_ACTION = "choose_category"
ADD_CATEGORY = "add_category"

ORDERS_PAGE_SIZE = 5
PRODUCTS_PAGE_SIZE = 5
CATEGORY_MAX_TITLE_LENGTH = 100
PRODUCT_MAX_NAME_LENGTH = 80
DESCRIPTION_MAX_LENGTH = 255
INGREDIENTS_MAX_LENGTH = 255
TERMINAL_ORDER_STATUSES = {OrderStatus.COMPLETED, OrderStatus.CANCELLED}


STATUS_LABELS = {
    OrderStatus.NEW: "🆕 Новый",
    OrderStatus.DELIVERING: "🚚 В доставке",
    OrderStatus.COMPLETED: "🏁 Завершен",
    OrderStatus.CANCELLED: "🚫 Отменен",
}

PAYMENT_METHOD_LABELS = {
    PaymentMethod.CASH: "наличными",
    PaymentMethod.BANK_TRANSFER: "банковским переводом",
}
