from aiogram import Bot, F, types
from aiogram.fsm.context import FSMContext
from aiogram.utils.chat_action import ChatActionSender
from dishka import FromDishka

from src.application.dto import NewCategory
from src.application.interactors import CreateCategoryInteractor
from src.bot.constants import ADD_CATEGORY, CATEGORY_MAX_TITLE_LENGTH
from src.bot.keyboards import (
    build_product_creation_cancellation_button,
    build_return_to_main_menu,
)
from src.bot.routers.products import admin_products
from src.bot.states import CategoryForm
from src.bot.utils import admin_required
from src.config import Config
from src.infrastructure import logger


@admin_products.callback_query(F.data == ADD_CATEGORY)
@admin_required
async def cmd_add_category(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    await start_category_creation(callback.message, bot, state)


async def start_category_creation(message: types.Message, bot: Bot, state: FSMContext):
    await state.clear()

    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.edit_text(
            "Введите название категории:",
            reply_markup=build_product_creation_cancellation_button(),
        )
    await state.set_state(CategoryForm.title)


@admin_products.message(F.text, CategoryForm.title)
@admin_required
async def capture_title(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
    interactor: FromDishka[CreateCategoryInteractor],
):
    title = message.text

    if not title or not title.strip():
        await message.answer("Название не может быть пустым.")
        return

    title = title.strip()

    if title.isdigit():
        await message.answer("Название нужно отправить текстом.")
        return

    if len(title) > CATEGORY_MAX_TITLE_LENGTH:
        await message.answer(f"Название должно быть не длинее {CATEGORY_MAX_TITLE_LENGTH} символов.")
        return

    await state.update_data(title=title)

    category_data = await state.get_data()
    await state.clear()
    category_dto = NewCategory(title=category_data["title"])

    try:
        await interactor(dto=category_dto)
    except Exception as err:
        logger.warning("Error saving category=%s", err)
        await message.answer(
            "Добавление категории в данный момент невозможно. Попробуйте попытку позже",
            reply_markup=build_return_to_main_menu(),
        )
        return

    await message.answer("Данные сохранены", reply_markup=build_return_to_main_menu())
