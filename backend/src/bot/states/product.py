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
