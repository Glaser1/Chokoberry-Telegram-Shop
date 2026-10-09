from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.bot.callbacks import ProductsListCallback, UpdateProductCallback
from src.bot.constants import (
    BACK_TO_MAIN_MENU,
    PRODUCT_LIST_ACTION,
    PRODUCTS_PAGE_SIZE,
    SKIP_UPDATE_STEP,
    UPDATE_PRODUCT_ACTION,
)
from src.domain.entities import Product


def build_return_to_main_menu():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⬅️ Назад в главное меню",
        callback_data=BACK_TO_MAIN_MENU,
    )
    return builder.as_markup()


def build_product_creation_cancellation_button():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Отменить и вернуться в главное меню",
        callback_data=BACK_TO_MAIN_MENU,
    )
    return builder.as_markup()


def build_product_updating_cancellation_button():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Пропустить",
        callback_data=SKIP_UPDATE_STEP,
    )
    builder.button(
        text="Отменить и вернуться в главное меню",
        callback_data=BACK_TO_MAIN_MENU,
    )
    return builder.as_markup()


def build_products_list_button(
    products: list[Product],
    page: int = 0,
):
    builder = InlineKeyboardBuilder()

    start_offset = page * PRODUCTS_PAGE_SIZE
    end_offset = start_offset + PRODUCTS_PAGE_SIZE

    for product in products[start_offset:end_offset]:
        builder.row(
            InlineKeyboardButton(
                text=f"{product.name}",
                callback_data=UpdateProductCallback(id=product.id, action=UPDATE_PRODUCT_ACTION).pack(),
            )
        )

    buttons_row = []
    if page > 0:
        buttons_row.append(
            InlineKeyboardButton(
                text="⬅️",
                callback_data=ProductsListCallback(action=PRODUCT_LIST_ACTION, page=page - 1).pack(),
            ),
        )

    if end_offset < len(products):
        buttons_row.append(
            InlineKeyboardButton(
                text="➡️",
                callback_data=ProductsListCallback(action=PRODUCT_LIST_ACTION, page=page + 1).pack(),
            ),
        )

    if buttons_row:
        builder.row(*buttons_row)

    builder.row(
        InlineKeyboardButton(
            text="⬅️ Назад в главное меню",
            callback_data=BACK_TO_MAIN_MENU,
        )
    )
    return builder.as_markup()


def build_check_input_product_data_keyboard():
    kb_list = [
        [InlineKeyboardButton(text="✅Все верно", callback_data="correct")],
        [InlineKeyboardButton(text="❌Заполнить сначала", callback_data="incorrect")],
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=kb_list)
    return keyboard
