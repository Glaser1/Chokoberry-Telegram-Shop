from aiogram import Router

admin_products = Router()

from src.bot.routers.products import product_create, product_update, category_add  # noqa: F401, E402
