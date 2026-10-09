from aiogram.fsm.state import State, StatesGroup


class ProductForm(StatesGroup):
    name = State()
    description = State()
    price = State()
    ingredients = State()
    weight = State()
    image = State()
    fat = State()
    carbs = State()
    protein = State()
    kcal = State()
    check_state = State()


class UpdateProductForm(StatesGroup):
    id = State()
    name = State()
    description = State()
    price = State()
    ingredients = State()
    weight = State()
    image = State()
    fat = State()
    carbs = State()
    protein = State()
    kcal = State()
    check_state = State()


STATES_ORDER = {
    "UpdateProductForm:name": "UpdateProductForm:description",
    "UpdateProductForm:description": "UpdateProductForm:price",
    "UpdateProductForm:price": "UpdateProductForm:ingredients",
    "UpdateProductForm:ingredients": "UpdateProductForm:weight",
    "UpdateProductForm:weight": "UpdateProductForm:fat",
    "UpdateProductForm:fat": "UpdateProductForm:carbs",
    "UpdateProductForm:carbs": "UpdateProductForm:protein",
    "UpdateProductForm:protein": "UpdateProductForm:kcal",
    "UpdateProductForm:kcal": "UpdateProductForm:image",
    "UpdateProductForm:image": "UpdateProductForm:check_state",
}

NEXT_USER_STATE_INPUT_ORDER = {
    "UpdateProductForm:description": "Введите описание товара или пропустите шаг:",
    "UpdateProductForm:price": "Укажите цену за товар или пропустите шаг",
    "UpdateProductForm:ingredients": "Укажите список ингредиентов или пропустите шаг",
    "UpdateProductForm:weight": "Укажите вес товара или пропустите шаг",
    "UpdateProductForm:fat": "Укажите содержание жира (в граммах) или пропустите шаг",
    "UpdateProductForm:carbs": "Укажите содержание углеводов (в граммах) или пропустите шаг",
    "UpdateProductForm:protein": "Укажите содержание белка (в граммах) или пропустите шаг",
    "UpdateProductForm:kcal": "Укажите количество калорий или пропустите шаг",
    "UpdateProductForm:image": "Приложите изображение товара (файлом, без сжатия) или пропустите шаг",
}

STATES_MAPPER = {
    "UpdateProductForm:price": UpdateProductForm.price,
    "UpdateProductForm:description": UpdateProductForm.description,
    "UpdateProductForm:ingredients": UpdateProductForm.ingredients,
    "UpdateProductForm:weight": UpdateProductForm.weight,
    "UpdateProductForm:image": UpdateProductForm.image,
    "UpdateProductForm:fat": UpdateProductForm.fat,
    "UpdateProductForm:carbs": UpdateProductForm.carbs,
    "UpdateProductForm:protein": UpdateProductForm.protein,
    "UpdateProductForm:kcal": UpdateProductForm.kcal,
}
