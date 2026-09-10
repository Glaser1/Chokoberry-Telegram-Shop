from src.domain import OrderStatus, PaymentMethod

CANCEL_ORDER_CREATION_ACTION = "cancel_order_creation"
ORDER_LIST_ACTION = "get_filtered_orders"
GET_ORDER_ACTION = "get_order"
CANCEL_ORDER_ACTION = "cancel_order"
SET_ORDER_STATUS_ACTION = "set_order_status"

ADVANCE_ORDER_STATUS_ACTION = "update_order_status"
CHOOSE_ORDER_STATUS_ACTION = "choose_order_status"

SHOW_ORDER_FILTERS_CALLBACK_DATA = "order_status_kb"

ORDERS_PAGE_SIZE = 5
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
