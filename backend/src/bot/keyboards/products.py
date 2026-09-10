from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.bot.constants import CANCEL_ORDER_CREATION_ACTION


def build_product_creation_cancellation_button():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Отменить добавление товара",
        callback_data=CANCEL_ORDER_CREATION_ACTION,
    )
    return builder.as_markup()
