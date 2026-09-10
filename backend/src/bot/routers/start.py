from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from dishka import FromDishka

from src.bot.keyboards import build_order_status_filter_keyboard
from src.config import Config
from src.infrastructure import logger

start_router = Router()


@start_router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext, config: FromDishka[Config]):
    await state.clear()

    user_id = None

    if message.from_user:
        user_id = message.from_user.id

    admin_ids = config.admin_ids or []
    logger.info(
        "Start command received: user_id=%s is_admin=%s", user_id, user_id in admin_ids
    )

    if user_id in admin_ids:
        await message.answer(
            "Привет! Это магазин чокоберри. Вы можете ознакомиться с каталогом, просмотреть список заказов или добавить новый продукт по команде '/create_product'",
            reply_markup=build_order_status_filter_keyboard(),
        )
        return

    welcome_message = "Привет! Это магазин чокоберри. Вы можете ознакомиться с каталогом, нажав на кнопку."
    await message.answer(
        text=welcome_message,
    )
