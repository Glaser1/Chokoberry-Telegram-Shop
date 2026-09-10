__all__ = (
    # all routers
    "auth_router",
    "products_router",
    "carts_router",
    "orders_router",
    "admin_router",
)

from .admin import router as admin_router
from .auth import router as auth_router
from .carts import router as carts_router
from .orders import router as orders_router
from .products import router as products_router
