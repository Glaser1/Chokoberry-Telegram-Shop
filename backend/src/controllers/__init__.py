from fastapi import APIRouter

from .admin import router as admin_router
from .auth import router as auth_router
from .carts import router as carts_router
from .orders import router as orders_router
from .products import router as products_router

api_router = APIRouter(prefix="/api")
api_router.include_router(auth_router)
api_router.include_router(products_router)
api_router.include_router(carts_router)
api_router.include_router(orders_router)
api_router.include_router(admin_router)
