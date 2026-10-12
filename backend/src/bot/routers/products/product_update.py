import io

from aiogram import Bot, F, types
from aiogram.fsm.context import FSMContext
from aiogram.utils.chat_action import ChatActionSender
from dishka import FromDishka
from pydantic import ValidationError
from sqlalchemy import desc

from src.application.dto import UpdateProduct, UploadedImage
from src.application.interactors import GetCategoriesInteractor, GetProductsInteractor, UpdateProductInteractor
from src.application.schemas import ProductUpdate
from src.bot.callbacks import CategorySelectCallback, ProductsListCallback, UpdateProductCallback
from src.bot.constants import (
    CANCEL_ORDER_CREATION_ACTION,
    CHOOSE_CATEGORY_ACTION,
    DESCRIPTION_MAX_LENGTH,
    INGREDIENTS_MAX_LENGTH,
    PRODUCT_LIST_ACTION,
    SKIP_UPDATE_STEP,
    UPDATE_PRODUCT_ACTION,
)
from src.bot.keyboards import (
    build_categories_list_button,
    build_check_input_product_data_keyboard,
    build_product_updating_cancellation_button,
    build_products_list_button,
    build_return_to_main_menu,
)
from src.bot.routers.products import admin_products
from src.bot.states import PRODUCT_STATE_HELP_TEXT, PRODUCT_STATE_ORDER, STATE_MAPPER, UpdateProductForm
from src.bot.utils import admin_required, format_field
from src.config import Config
from src.infrastructure import logger


@admin_products.callback_query(ProductsListCallback.filter(F.action == PRODUCT_LIST_ACTION))
@admin_required
async def list_products(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    callback_data: ProductsListCallback,
    bot: FromDishka[Bot],
    interactor: FromDishka[GetProductsInteractor],
):
    products = await interactor()

    if products:
        await callback.message.edit_text(
            text="Пожалуйста, выберите товар:",
            reply_markup=build_products_list_button(products, callback_data.page),
        )
    else:
        (
            await callback.message.edit_text(
                text="Товаров в меню нет", reply_markup=build_product_updating_cancellation_button()
            ),
        )

    await callback.answer()


@admin_products.callback_query(UpdateProductCallback.filter(F.action == UPDATE_PRODUCT_ACTION))
@admin_required
async def cmd_product_updating(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    callback_data: UpdateProductCallback,
    bot: FromDishka[Bot],
    state: FSMContext,
):
    await start_product_updating(callback.message, bot, state, callback_data.id)


async def start_product_updating(message: types.Message, bot: Bot, state: FSMContext, product_id: int | None):
    await state.clear()
    await state.update_data(id=product_id)

    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.edit_text(
            "Укажите новое имя или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.name)


@admin_products.message(F.text, UpdateProductForm.name)
@admin_required
async def update_name(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    name = message.text

    if not name or not name.strip():
        await message.answer("Название не может быть пустым.")
        return

    name = name.strip()

    if name.isdigit():
        await message.answer("Название нужно отправить текстом.")
        return

    if len(name) > 80:
        await message.answer("Название должно быть не длинее 80 символов.")
        return

    await state.update_data(name=name)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Введите описание товара или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )

    await state.set_state(UpdateProductForm.description)


@admin_products.callback_query(F.data == SKIP_UPDATE_STEP)
@admin_required
async def skip_update_step(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    interactor: FromDishka[GetCategoriesInteractor],
    state: FSMContext,
):
    current_state = await state.get_state()
    next_state = PRODUCT_STATE_ORDER.get(str(current_state), str(current_state))
    help_text = PRODUCT_STATE_HELP_TEXT.get(next_state)

    if next_state == "UpdateProductForm:category_id":
        categories = await interactor()
        kb = build_categories_list_button(categories, on_update=True)

    elif next_state != "UpdateProductForm:check_state":
        kb = build_product_updating_cancellation_button().as_markup()

    else:
        kb = build_check_input_product_data_keyboard()
        data = await state.get_data()

        fields = [
            format_field(data, "Название", "name"),
            format_field(data, "Описание", "description"),
            format_field(data, "Цена", "price", " ₽"),
            format_field(data, "Ингредиенты", "ingredients"),
            format_field(data, "Жиры", "fat", " г"),
            format_field(data, "Углеводы", "carbs", " г"),
            format_field(data, "Белки", "protein", " г"),
            format_field(data, "Калории", "kcal"),
            format_field(data, "Категория", "category_title"),
        ]

        help_text = "\n".join(fields) + "\n\nПодтверждаете данные?"

    await state.set_state(STATE_MAPPER.get(next_state, next_state))

    async with ChatActionSender.typing(bot=bot, chat_id=callback.message.chat.id):
        await callback.message.answer(
            help_text,
            reply_markup=kb,
        )


@admin_products.message(F.text, UpdateProductForm.description)
@admin_required
async def update_description(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    description = message.text

    if description and description.strip():
        description = description.strip()
        if len(description) > DESCRIPTION_MAX_LENGTH:
            await message.answer(f"Описание должно быть не длинее {DESCRIPTION_MAX_LENGTH} символов.")
            return
    else:
        await message.answer("Описание не может быть пустым.")
        return

    await state.update_data(description=description)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите цену за товар или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.price)


@admin_products.message(F.text, UpdateProductForm.price)
@admin_required
async def update_price(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    price = message.text

    if not price or not price.strip():
        await message.answer("Цена не может быть пустой.")
        return

    price = price.strip()

    if not price.isdigit():
        await message.answer("Цену нужно отправить числом.")
        return

    if int(price) < 1:
        await message.answer("Цена должна быть положительным числом.")
        return

    await state.update_data(price=price)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите список ингредиентов или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.ingredients)


@admin_products.message(F.text, UpdateProductForm.ingredients)
@admin_required
async def update_ingredients(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    ingredients = message.text

    if not ingredients or not ingredients.strip():
        await message.answer("Список ингредиентов не может быть пустым.")
        return
    ingredients = ingredients.strip()

    if len(ingredients) > INGREDIENTS_MAX_LENGTH:
        await message.answer(f"Список ингредиентов должен быть не длинее {INGREDIENTS_MAX_LENGTH} символов.")
        return

    await state.update_data(ingredients=ingredients)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите вес товара или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.weight)


@admin_products.message(F.text, UpdateProductForm.weight)
@admin_required
async def update_weight(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    weight = message.text.strip()

    if not weight:
        await message.answer("Вес не может быть пустым.")
        return

    if not weight.isdigit():
        await message.answer("Вес нужно отправить числом.")
        return

    await state.update_data(weight=weight)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите содержание жира (в граммах) или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.fat)


@admin_products.message(F.text, UpdateProductForm.fat)
@admin_required
async def update_fat(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    fat = message.text.strip()

    if not fat:
        await message.answer("Содержание жира не может быть пустым.")
        return

    if not fat.isdigit():
        await message.answer("Содержание жира нужно отправить числом.")
        return

    await state.update_data(fat=fat)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите содержание углеводов (в граммах) или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.carbs)


@admin_products.message(F.text, UpdateProductForm.carbs)
@admin_required
async def update_carbs(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    carbs = message.text.strip()

    if not carbs:
        await message.answer("Содержание углеводов не может быть пустым.")
        return

    if not carbs.isdigit():
        await message.answer("Содержание углеводов нужно отправить числом.")
        return

    await state.update_data(carbs=carbs)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите содержание белка (в граммах) или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.protein)


@admin_products.message(F.text, UpdateProductForm.protein)
@admin_required
async def update_protein(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    protein = message.text.strip()

    if not protein:
        await message.answer("Содержание белков не может быть пустым.")
        return

    if not protein.isdigit():
        await message.answer("Содержание белков нужно отправить числом.")
        return

    await state.update_data(protein=protein)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Укажите количество калорий или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.kcal)


@admin_products.message(F.text, UpdateProductForm.kcal)
@admin_required
async def update_kcal(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    interactor: FromDishka[GetCategoriesInteractor],
    state: FSMContext,
):
    kcal = message.text.strip()

    if not kcal:
        await message.answer("Количество калорий не может быть пустым.")
        return

    if not kcal.isdigit():
        await message.answer("Количество калорий нужно отправить числом.")
        return

    await state.update_data(kcal=kcal)

    categories = await interactor()
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        await message.answer(
            "Выберите категорию товара или пропустите шаг:",
            reply_markup=build_categories_list_button(categories, on_update=True),
        )
    await state.set_state(UpdateProductForm.category_id)


@admin_products.callback_query(
    CategorySelectCallback.filter(F.action == CHOOSE_CATEGORY_ACTION), UpdateProductForm.category_id
)
@admin_required
async def update_category(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    callback_data: CategorySelectCallback,
    bot: FromDishka[Bot],
    state: FSMContext,
):
    await state.update_data(category_id=callback_data.category_id)
    await state.update_data(category_title=callback_data.category_title)
    async with ChatActionSender.typing(bot=bot, chat_id=callback.message.chat.id):
        await callback.message.answer(
            "Приложите изображение товара (файлом, без сжатия) или пропустите шаг:",
            reply_markup=build_product_updating_cancellation_button().as_markup(),
        )
    await state.set_state(UpdateProductForm.image)


@admin_products.message(F.photo, UpdateProductForm.image)
@admin_required
async def capture_invalid_image_attachment_method_on_update(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    await message.answer("Изображение товара нужно отправить файлом, без сжатия.")
    return


@admin_products.message(F.document.mime_type.startswith("image/"), UpdateProductForm.image)
@admin_required
async def update_image(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    image_id = message.document.file_id

    await state.update_data(image=image_id)
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        data = await state.get_data()

        fields = [
            format_field(data, "Название", "name"),
            format_field(data, "Описание", "description"),
            format_field(data, "Цена", "price", " ₽"),
            format_field(data, "Ингредиенты", "ingredients"),
            format_field(data, "Жиры", "fat", " г"),
            format_field(data, "Углеводы", "carbs", " г"),
            format_field(data, "Белки", "protein", " г"),
            format_field(data, "Калории", "kcal"),
            format_field(data, "Категория", "category_title"),
        ]

        text = "\n".join(fields) + "\n\nПодтверждаете данные?"

        await message.answer(text=text, reply_markup=build_check_input_product_data_keyboard())
    await state.set_state(UpdateProductForm.check_state)


@admin_products.message(UpdateProductForm.image)
@admin_required
async def capture_invalid_image_on_update(
    message: types.Message,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    await message.answer("Изображение товара нужно отправить файлом, без сжатия.")


@admin_products.callback_query(F.data == "correct", UpdateProductForm.check_state)
@admin_required
async def check_state(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
    interactor: FromDishka[UpdateProductInteractor],
):
    product_form_data = await state.get_data()
    product_data = {
        "id": product_form_data.get("id"),
        "name": product_form_data.get("name"),
        "description": product_form_data.get("description"),
        "category_id": product_form_data.get("category_id"),
        "price": product_form_data.get("price"),
        "ingredients": product_form_data.get("ingredients"),
        "weight": f"{product_form_data.get('weight')}g",
        "macros": {
            "fat": f"{product_form_data.get('fat')}g",
            "carbs": f"{product_form_data.get('carbs')}g",
            "protein": f"{product_form_data.get('protein')}g",
            "kcal": f"{product_form_data.get('kcal')}",
        },
    }

    try:
        payload = ProductUpdate.model_validate(product_data)
    except ValidationError as err:
        logger.warning("Product input data validation error: %s", err)
        await callback.message.edit_text(
            "Сохранение товара невозможно. Проверьте корректность введенных данных",
            reply_markup=build_return_to_main_menu(),
        )
        await callback.answer()
        return

    product_dto = UpdateProduct(
        product_id=payload.id,
        description=payload.description,
        name=payload.name,
        weight=payload.weight,
        price=payload.price,
        ingredients=payload.ingredients,
        category_id=payload.category_id,
        macros=payload.macros.model_dump() if payload.macros else None,
    )

    image_id = product_form_data.get("image")
    await state.clear()

    if image_id:
        file_info = await bot.get_file(image_id)

        image_in_memory = io.BytesIO()
        await bot.download_file(file_info.file_path, image_in_memory)
        image_in_memory.seek(0)

        image_dto = UploadedImage(
            filename=file_info.file_path.split("/")[-1],
            file=image_in_memory,
        )
        product_dto.image = image_dto

    try:
        await interactor(dto=product_dto)
    except Exception as err:
        logger.warning("Error saving product: %s", err)
        await callback.message.edit_text(
            "Обновление товара в данный момент невозможно. Попробуйте попытку позже",
            reply_markup=build_return_to_main_menu(),
        )
        await callback.answer()
        return

    await callback.message.edit_text("Данные обновлены", reply_markup=build_return_to_main_menu())
    await callback.answer()


@admin_products.callback_query(F.data == "incorrect", UpdateProductForm.check_state)
@admin_required
async def restart_product_updation(
    callback: types.CallbackQuery,
    config: FromDishka[Config],
    bot: FromDishka[Bot],
    state: FSMContext,
):
    product_form_data = await state.get_data()
    product_id = product_form_data.get("id")
    await start_product_updating(callback.message, bot, state, product_id)
    await callback.answer()


@admin_products.callback_query(F.data == CANCEL_ORDER_CREATION_ACTION)
@admin_required
async def cmd_cancel_product_creation(callback: types.CallbackQuery, config: FromDishka[Config], state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Процесс добавления товара отменен.", reply_markup=build_return_to_main_menu())
    await callback.answer()
