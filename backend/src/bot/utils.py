from functools import wraps
from typing import Any

from aiogram import types
from dishka import FromDishka

from src.bot.constants import PAYMENT_METHOD_LABELS, STATUS_LABELS
from src.config import Config
from src.domain.entities import OrderStatus, PaymentMethod
from src.infrastructure import logger


def format_price(value: int) -> str:
    return f"{value:,}".replace(",", " ") + " ₽"


def format_datetime(value) -> str:
    if value is None:
        return "не указано"

    return value.strftime("%d.%m.%Y %H:%M")


def get_status_label(status: OrderStatus) -> str:
    return STATUS_LABELS.get(status, status.value)


def get_payment_method_label(payment_method: PaymentMethod) -> str:
    return PAYMENT_METHOD_LABELS.get(payment_method, payment_method.value)


def format_field(data: dict[str, Any], label: str, key: str, unit: str = "") -> str:
    value = data.get(key)
    if value is None or value == "":
        value = "None"
    else:
        value = f"{value}{unit}"

    return f"{label}: {value}"


def admin_required(handler):
    @wraps(handler)
    async def wrapped_handler(
        event: types.CallbackQuery | types.Message,
        config: FromDishka[Config],
        *args,
        **kwargs,
    ):
        user = event.from_user
        user_id = user.id if user else None
        admin_ids = config.admin_ids or []

        if user_id not in admin_ids:
            if isinstance(event, types.CallbackQuery):
                logger.warning(
                    "Rejected non-admin callback: user_id=%s callback_data=%s",
                    user_id,
                    event.data,
                )
                await event.answer(text="Действие запрещено", show_alert=True)
                return

            if isinstance(event, types.Message):
                logger.warning(
                    "Rejected non-admin message: user_id=%s text=%s",
                    user_id,
                    event.text,
                )
                await event.answer(text="Действие запрещено")
                return

            logger.warning(
                "Rejected non-admin event: user_id=%s event_type=%s",
                user_id,
                type(event).__name__,
            )
            return

        if isinstance(event, types.CallbackQuery):
            logger.debug(
                "Accepted admin callback: user_id=%s callback_data=%s",
                user_id,
                event.data,
            )
        elif isinstance(event, types.Message):
            logger.debug("Accepted admin message: user_id=%s text=%s", user_id, event.text)

        return await handler(event, config, *args, **kwargs)

    return wrapped_handler
