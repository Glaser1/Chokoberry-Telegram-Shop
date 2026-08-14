__all__ = (
    # all routers
    "auth_router",
    "products_router",
)

from .auth import router as auth_router
from .products import router as products_router
