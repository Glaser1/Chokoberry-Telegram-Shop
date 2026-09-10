from aiogram import Bot, F, Router, types
from dishka import FromDishka

from src.application.interactors import (
    GetOrderByIdInteractor,
    GetOrdersInteractor,
    GetUserInteractor,
    SetOrderStatusInteractor,
    UpdateOrderStatusInteractor,
)
from src.bot.callbacks import OrderActionCallback, OrderListCallback
from src.bot.constants import (
    ADVANCE_ORDER_STATUS_ACTION,
    CANCEL_ORDER_ACTION,
    CHOOSE_ORDER_STATUS_ACTION,
    GET_ORDER_ACTION,
    ORDER_LIST_ACTION,
    SET_ORDER_STATUS_ACTION,
    SHOW_ORDER_FILTERS_CALLBACK_DATA,
    TERMINAL_ORDER_STATUSES,
)
from src.bot.keyboards import (
    build_back_to_filtered_orders_keyboard,
    build_cancel_order_confirmation_keyboard,
    build_filtered_orders_keyboard,
    build_order_details_keyboard,
    build_order_status_filter_keyboard,
    build_order_status_selection_keyboard,
)
from src.bot.renderers import render_admin_order_details
from src.bot.utils import admin_required, get_status_label
from src.config import Config
from src.domain import OrderStatus
from src.infrastructure import logger
from src.infrastructure.exceptions import OrderStatusNotChangedError

admin_orders = Router()


async def notify_customer_about_status_change(
    bot: Bot, order, get_user_interactor: FromDishka[GetUserInteractor]
) -> None:
    logger.info(
        "Preparing customer status notification: order_id=%s order_number=%s customer_tg_user_id=%s status=%s",
        order.id,
        order.order_number,
        order.customer_snapshot_user_id,
        order.status,
    )

    user = await get_user_interactor(order.customer_snapshot_user_id)
    if user is None:
        logger.warning(
            "Customer notification skipped: user not found for tg_user_id=%s order_id=%s",
            order.customer_snapshot_user_id,
            order.id,
        )
        return

    try:
        await bot.send_message(
            text=f"Статус вашего заказа {order.order_number} изменен на: {get_status_label(order.status)}",
            chat_id=user.tg_user_id,
        )
    except Exception:
        logger.exception(
            "Failed to send customer status notification: tg_user_id=%s order_id=%s status=%s",
            user.tg_user_id,
            order.id,
            order.status,
        )
        return

    logger.info(
        "Customer status notification sent: tg_user_id=%s order_id=%s status=%s",
        user.tg_user_id,
        order.id,
        order.status,
    )


@admin_orders.callback_query(
    OrderActionCallback.filter(F.action == ADVANCE_ORDER_STATUS_ACTION)
)
@admin_required
async def advance_order_status_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    callback_data: OrderActionCallback,
    get_order_interactor: FromDishka[GetOrderByIdInteractor],
    update_order_status_interactor: FromDishka[UpdateOrderStatusInteractor],
    get_user_interactor: FromDishka[GetUserInteractor],
):
    logger.info(
        "Admin requested next order status: admin_id=%s order_id=%s list_status=%s page=%s",
        callback.from_user.id,
        callback_data.order_id,
        callback_data.list_status,
        callback_data.page,
    )
    order = await get_order_interactor(callback_data.order_id)

    if order is None:
        logger.warning(
            "Order status advance failed: order not found order_id=%s",
            callback_data.order_id,
        )
        await callback.message.edit_text(text="Заказ не найден или был удален")
        await callback.answer()
        return

    if order.status in TERMINAL_ORDER_STATUSES:
        logger.info(
            "Order status advance skipped: order has terminal status order_id=%s status=%s",
            callback_data.order_id,
            order.status,
        )
        await callback.message.edit_text(
            text=render_admin_order_details(order),
            parse_mode="HTML",
        )
        await callback.answer("У заказа уже финальный статус", show_alert=True)
        return

    back_to_orders_keyboard = build_back_to_filtered_orders_keyboard(
        callback_data.list_status, callback_data.page
    )

    try:
        updated_order = await update_order_status_interactor(callback_data.order_id)
    except OrderStatusNotChangedError:
        logger.info(
            "Order status advance rejected: next status is equal to the current one order_id=%s current_status=%s",
            callback_data.order_id,
            order.status,
        )
        await callback.answer(text="Этот статус уже установлен", show_alert=True)
        return

    if updated_order is None:
        logger.warning(
            "Order status advance failed after update attempt: order_id=%s",
            callback_data.order_id,
        )
        await callback.message.edit_text(
            text="Заказ не найден или был удален.",
            reply_markup=back_to_orders_keyboard,
        )
        await callback.answer()
        return

    logger.info(
        "Order status advanced: order_id=%s from_status=%s to_status=%s",
        updated_order.id,
        order.status,
        updated_order.status,
    )
    await callback.message.edit_text(
        text=render_admin_order_details(updated_order),
        reply_markup=back_to_orders_keyboard,
        parse_mode="HTML",
    )
    await callback.answer("Статус обновлен")

    await notify_customer_about_status_change(bot, updated_order, get_user_interactor)


@admin_orders.callback_query(
    OrderActionCallback.filter(F.action == SET_ORDER_STATUS_ACTION)
)
@admin_required
async def set_order_status_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    callback_data: OrderActionCallback,
    set_order_interactor: FromDishka[SetOrderStatusInteractor],
    get_user_interactor: FromDishka[GetUserInteractor],
):
    logger.info(
        "Admin requested manual order status change: admin_id=%s order_id=%s target_status=%s list_status=%s page=%s",
        callback.from_user.id,
        callback_data.order_id,
        callback_data.status,
        callback_data.list_status,
        callback_data.page,
    )

    if callback_data.status is None:
        logger.warning(
            "Manual order status change rejected: missing status order_id=%s",
            callback_data.order_id,
        )
        await callback.answer("Статус не передан", show_alert=True)
        return

    try:
        status = OrderStatus(callback_data.status)
    except ValueError:
        logger.warning(
            "Manual order status change rejected: invalid status order_id=%s status=%s",
            callback_data.order_id,
            callback_data.status,
        )
        await callback.answer(text="Некорректный статус")
        return

    if status == OrderStatus.CANCELLED:
        logger.info(
            "Manual order status change requires cancellation confirmation: order_id=%s",
            callback_data.order_id,
        )
        await callback.message.edit_text(
            text="🚫 <b>Отменить заказ?</b>\n\nЭто действие изменит статус заказа на «Отменен».",
            reply_markup=build_cancel_order_confirmation_keyboard(callback_data),
            parse_mode="HTML",
        )
        await callback.answer()
        return

    back_to_orders_keyboard = build_back_to_filtered_orders_keyboard(
        callback_data.list_status, callback_data.page
    )

    try:
        updated_order = await set_order_interactor(
            callback_data.order_id, status=status
        )
    except OrderStatusNotChangedError:
        logger.info(
            "Manual order status change rejected: target status is equal to the current one order_id=%s target_status=%s",
            callback_data.order_id,
            status,
        )
        await callback.answer(text="Этот статус уже установлен", show_alert=True)
        return

    if updated_order is None:
        logger.warning(
            "Manual order status change failed: order not found order_id=%s",
            callback_data.order_id,
        )
        await callback.message.edit_text(
            text="Заказ не найден или был удален",
            reply_markup=back_to_orders_keyboard,
        )
        await callback.answer()
        return

    logger.info(
        "Manual order status changed: order_id=%s status=%s",
        updated_order.id,
        updated_order.status,
    )
    await callback.message.edit_text(
        text=render_admin_order_details(updated_order),
        reply_markup=back_to_orders_keyboard,
        parse_mode="HTML",
    )
    await callback.answer("Статус обновлен")

    await notify_customer_about_status_change(bot, updated_order, get_user_interactor)


@admin_orders.callback_query(
    OrderActionCallback.filter(F.action == CANCEL_ORDER_ACTION)
)
@admin_required
async def confirm_order_cancellation_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    callback_data: OrderActionCallback,
    set_order_interactor: FromDishka[SetOrderStatusInteractor],
    get_user_interactor: FromDishka[GetUserInteractor],
):
    logger.info(
        "Admin confirmed order cancellation: admin_id=%s order_id=%s list_status=%s page=%s",
        callback.from_user.id,
        callback_data.order_id,
        callback_data.list_status,
        callback_data.page,
    )
    back_to_orders_keyboard = build_back_to_filtered_orders_keyboard(
        callback_data.list_status, callback_data.page
    )

    try:
        updated_order = await set_order_interactor(
            callback_data.order_id, status=OrderStatus.CANCELLED
        )
    except OrderStatusNotChangedError:
        logger.info(
            "Order cancellation rejected: order is already cancelled order_id=%s",
            callback_data.order_id,
        )
        await callback.answer(text="Заказ уже отменен", show_alert=True)
        return

    if updated_order is None:
        logger.warning(
            "Order cancellation failed: order not found order_id=%s",
            callback_data.order_id,
        )
        await callback.message.edit_text(
            text="Заказ не найден или был удален.",
            reply_markup=back_to_orders_keyboard,
        )
        await callback.answer()
        return

    logger.info("Order cancelled: order_id=%s", updated_order.id)
    await callback.message.edit_text(
        text=render_admin_order_details(updated_order),
        reply_markup=back_to_orders_keyboard,
        parse_mode="HTML",
    )
    await callback.answer("Заказ отменен")

    await notify_customer_about_status_change(bot, updated_order, get_user_interactor)


@admin_orders.callback_query(
    OrderActionCallback.filter(F.action == CHOOSE_ORDER_STATUS_ACTION)
)
@admin_required
async def choose_order_status_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    callback_data: OrderActionCallback,
):
    logger.info(
        "Admin opened manual status selection: admin_id=%s order_id=%s list_status=%s page=%s",
        callback.from_user.id,
        callback_data.order_id,
        callback_data.list_status,
        callback_data.page,
    )

    await callback.message.edit_text(
        text="Выберите новый статус:",
        reply_markup=build_order_status_selection_keyboard(callback_data),
    )
    await callback.answer()


@admin_orders.callback_query(OrderActionCallback.filter(F.action == GET_ORDER_ACTION))
@admin_required
async def show_order_details_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    callback_data: OrderActionCallback,
    get_order_interactor: FromDishka[GetOrderByIdInteractor],
):
    order_id = callback_data.order_id
    logger.info(
        "Admin requested order details: admin_id=%s order_id=%s list_status=%s page=%s",
        callback.from_user.id,
        order_id,
        callback_data.list_status,
        callback_data.page,
    )
    order = await get_order_interactor(order_id)

    if order is None:
        logger.warning(
            "Order details request failed: order not found order_id=%s", order_id
        )
        await callback.message.edit_text("Заказ не найден или был удален")
        await callback.answer()
        return

    await callback.message.edit_text(
        text=render_admin_order_details(order),
        parse_mode="HTML",
        reply_markup=build_order_details_keyboard(order, callback_data),
    )
    await callback.answer()


@admin_orders.callback_query(OrderListCallback.filter(F.action == ORDER_LIST_ACTION))
@admin_required
async def show_filtered_orders_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    callback_data: OrderListCallback,
    get_orders_interactor: FromDishka[GetOrdersInteractor],
):
    logger.info(
        "Admin requested filtered orders: admin_id=%s status=%s page=%s",
        callback.from_user.id,
        callback_data.status,
        callback_data.page,
    )

    try:
        status = (
            OrderStatus(callback_data.status)
            if callback_data.status is not None
            else None
        )
    except ValueError:
        logger.warning(
            "Filtered orders request rejected: invalid status=%s admin_id=%s",
            callback_data.status,
            callback.from_user.id,
        )
        await callback.answer(text="Некорректный фильтр заказов", show_alert=True)
        return

    orders = await get_orders_interactor(status=status)
    logger.info(
        "Filtered orders loaded: admin_id=%s status=%s page=%s orders_count=%s",
        callback.from_user.id,
        callback_data.status,
        callback_data.page,
        len(orders),
    )

    if orders:
        await callback.message.edit_text(
            text="Пожалуйста, выберите заказ: ",
            reply_markup=build_filtered_orders_keyboard(
                orders=orders,
                status=callback_data.status,
                page=callback_data.page,
            ),
        )
    else:
        await callback.message.edit_text(
            text="В выбранной категории заказов нет",
            reply_markup=build_filtered_orders_keyboard(
                orders=orders,
                status=callback_data.status,
                page=callback_data.page,
            ),
        )

    await callback.answer()


@admin_orders.callback_query(F.data == SHOW_ORDER_FILTERS_CALLBACK_DATA)
@admin_required
async def show_order_filters_handler(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
):
    logger.info("Admin opened order status filters: admin_id=%s", callback.from_user.id)
    await callback.message.edit_text(
        text="Выберите заказы в нужной категории",
        reply_markup=build_order_status_filter_keyboard(),
    )
    await callback.answer()
