from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, status, HTTPException

from src.controllers.schema import ProductRead
from src.application.interactors import GetProductInteractor, GetProductsInteractor
from src.domain.entities import Product

router = APIRouter(prefix="/products", tags=["products"], route_class=DishkaRoute)


@router.get(path="/", response_model=list[ProductRead], status_code=status.HTTP_200_OK)
async def get_products(
    async_session: FromDishka[AsyncSession], interactor: FromDishka[GetProductsInteractor]
) -> list[Product] | None:
    return await interactor()


@router.get(
    path="/{product_id}/",
    response_model=ProductRead,
    status_code=status.HTTP_200_OK,
)
async def get_product_by_id(
    async_session: FromDishka[AsyncSession],
    interactor: FromDishka[GetProductInteractor],
    product_id: int,
) -> Product:
    product = await interactor(product_id)

    if product is not None:
        return product

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Product {product_id} not found.",
    )
