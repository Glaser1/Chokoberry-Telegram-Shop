from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dishka import FromDishka

from src.bot.callbacks import ProductsListCallback
from src.bot.constants import (
    BACK_TO_MAIN_MENU,
    CREATE_PRODUCT_ACTION,
    PRODUCT_LIST_ACTION,
    SHOW_ORDER_FILTERS_CALLBACK_DATA,
    ADD_CATEGORY,
)
from src.config import Config
from src.infrastructure import logger

start_router = Router()


def build_start_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(
        text="Заказы",
        callback_data=SHOW_ORDER_FILTERS_CALLBACK_DATA,
    )
    builder.button(
        text="Добавить продукт",
        callback_data=CREATE_PRODUCT_ACTION,
    )
    builder.button(
        text="Изменить продукт",
        callback_data=ProductsListCallback(action=PRODUCT_LIST_ACTION),
    )
    builder.button(
        text="Добавить категорию",
        callback_data=ADD_CATEGORY,
    )
    builder.adjust(2)
    return builder.as_markup()


@start_router.callback_query(F.data == BACK_TO_MAIN_MENU)
async def main_menu(callback: CallbackQuery, config: FromDishka[Config], state: FSMContext):
    await state.clear()

    user_id = None

    if callback.from_user.id:
        user_id = callback.from_user.id

    admin_ids = config.admin_ids or []
    logger.info("Mein menu callback received: user_id=%s is_admin=%s", user_id, user_id in admin_ids)

    if user_id in admin_ids:
        await callback.message.edit_text(
            "Вы можете ознакомиться с меню, просмотреть список заказов, добавить новый или изменить старый продукт.",
            reply_markup=build_start_keyboard(),
        )
        return


@start_router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext, config: FromDishka[Config]):
    await state.clear()

    user_id = None

    if message.from_user:
        user_id = message.from_user.id

    admin_ids = config.admin_ids or []
    logger.info("Start command received: user_id=%s is_admin=%s", user_id, user_id in admin_ids)

    if user_id in admin_ids:
        await message.answer(
            "Привет! Это магазин чокоберри. Вы можете ознакомиться с меню, просмотреть список заказов, добавить новый или изменить старый продукт.",
            reply_markup=build_start_keyboard(),
        )
        return

    welcome_message = "Привет! Это магазин чокоберри. Вы можете ознакомиться с меню, нажав на кнопку."
    await message.answer(
        text=welcome_message,
    )
