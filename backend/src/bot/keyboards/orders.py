from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.bot.callbacks import OrderActionCallback, OrderListCallback
from src.bot.constants import (
    ADVANCE_ORDER_STATUS_ACTION,
    CANCEL_ORDER_ACTION,
    CHOOSE_ORDER_STATUS_ACTION,
    GET_ORDER_ACTION,
    ORDER_LIST_ACTION,
    ORDERS_PAGE_SIZE,
    SET_ORDER_STATUS_ACTION,
    SHOW_ORDER_FILTERS_CALLBACK_DATA,
    STATUS_LABELS,
    TERMINAL_ORDER_STATUSES,
)
from src.bot.utils import format_price
from src.domain import OrderStatus
from src.infrastructure import logger


def build_order_status_filter_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Все", callback_data=OrderListCallback(action=ORDER_LIST_ACTION)
    )
    builder.button(
        text="Новые",
        callback_data=OrderListCallback(
            action=ORDER_LIST_ACTION, status=OrderStatus.NEW.value
        ),
    )

    builder.button(
        text="В доставке",
        callback_data=OrderListCallback(
            action=ORDER_LIST_ACTION, status=OrderStatus.DELIVERING.value
        ),
    )
    builder.button(
        text="Завершенные",
        callback_data=OrderListCallback(
            action=ORDER_LIST_ACTION, status=OrderStatus.COMPLETED.value
        ),
    )
    builder.button(
        text="Отмененные",
        callback_data=OrderListCallback(
            action=ORDER_LIST_ACTION, status=OrderStatus.CANCELLED.value
        ),
    )
    builder.adjust(2)
    return builder.as_markup()


def build_back_to_filtered_orders_keyboard(status: str | None, page: int = 0):
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⬅️ К заказам категории",
        callback_data=OrderListCallback(
            action=ORDER_LIST_ACTION, status=status, page=page
        ),
    )
    return builder.as_markup()


def build_cancel_order_confirmation_keyboard(callback_data: OrderActionCallback):
    builder = InlineKeyboardBuilder()
    builder.button(
        text="🚫 Да, отменить заказ",
        callback_data=OrderActionCallback(
            action=CANCEL_ORDER_ACTION,
            order_id=callback_data.order_id,
            list_status=callback_data.list_status,
            page=callback_data.page,
        ),
    )
    builder.button(
        text="⬅️ Назад к заказу",
        callback_data=OrderActionCallback(
            action=GET_ORDER_ACTION,
            order_id=callback_data.order_id,
            list_status=callback_data.list_status,
            page=callback_data.page,
        ),
    )
    builder.adjust(1)
    return builder.as_markup()


def build_order_status_selection_keyboard(callback_data: OrderActionCallback):
    builder = InlineKeyboardBuilder()

    for status, label in STATUS_LABELS.items():
        builder.button(
            text=label,
            callback_data=OrderActionCallback(
                action=SET_ORDER_STATUS_ACTION,
                order_id=callback_data.order_id,
                status=status.value,
                list_status=callback_data.list_status,
                page=callback_data.page,
            ),
        )

    builder.button(
        text="⬅️ Назад к заказу",
        callback_data=OrderActionCallback(
            action=GET_ORDER_ACTION,
            order_id=callback_data.order_id,
            list_status=callback_data.list_status,
            page=callback_data.page,
        ),
    )
    builder.adjust(1)
    return builder.as_markup()


def build_order_details_keyboard(order, callback_data: OrderActionCallback):
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Установить статус заказа вручную",
        callback_data=OrderActionCallback(
            action=CHOOSE_ORDER_STATUS_ACTION,
            order_id=callback_data.order_id,
            list_status=callback_data.list_status,
            page=callback_data.page,
        ),
    )
    builder.button(
        text="⬅️ К заказам категории",
        callback_data=OrderListCallback(
            action=ORDER_LIST_ACTION,
            status=callback_data.list_status,
            page=callback_data.page,
        ),
    )

    if order.status not in TERMINAL_ORDER_STATUSES:
        builder.button(
            text="Обновить статус заказа",
            callback_data=OrderActionCallback(
                action=ADVANCE_ORDER_STATUS_ACTION,
                order_id=callback_data.order_id,
                list_status=callback_data.list_status,
                page=callback_data.page,
            ),
        )

    return builder.as_markup()


def build_filtered_orders_keyboard(
    orders,
    status: str | None,
    page: int = 0,
):
    builder = InlineKeyboardBuilder()

    start_offset = page * ORDERS_PAGE_SIZE
    end_offset = start_offset + ORDERS_PAGE_SIZE

    for order in orders[start_offset:end_offset]:
        if order.id is None:
            logger.warning(
                "Skipping order without id in admin order list: order_number=%s",
                order.order_number,
            )
            continue

        builder.row(
            InlineKeyboardButton(
                text=f"{order.order_number} · {order.customer_name} · {format_price(order.total_price)}",
                callback_data=OrderActionCallback(
                    action=GET_ORDER_ACTION,
                    order_id=order.id,
                    page=page,
                    list_status=status,
                ).pack(),
            )
        )
    buttons_row = []
    if page > 0:
        buttons_row.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=OrderListCallback(
                    action=ORDER_LIST_ACTION, page=page - 1, status=status
                ).pack(),
            ),
        )

    if end_offset < len(orders):
        buttons_row.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=OrderListCallback(
                    action=ORDER_LIST_ACTION, page=page + 1, status=status
                ).pack(),
            ),
        )

    if buttons_row:
        builder.row(*buttons_row)

    builder.row(
        InlineKeyboardButton(
            text="⬅️ Назад к фильтру заказов",
            callback_data=SHOW_ORDER_FILTERS_CALLBACK_DATA,
        )
    )
    return builder.as_markup()
