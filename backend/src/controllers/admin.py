from functools import wraps

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from telegram_webapp_auth.data import WebAppUser

from src.application.dto import CreateProduct, UploadedImage
from src.application.interactors import (
    CreateProductInteractor,
    GetOrdersInteractor,
    SetOrderStatusInteractor,
    UpdateOrderStatusInteractor,
)
from src.application.schemas import ProductSave
from src.config import Config
from src.controllers.schema import OrderRead, ProductRead, SetOrderStatus
from src.domain.entities import Order, OrderStatus, Product
from src.infrastructure.exceptions import (
    OrderStatusNotChangedError,
    ProductImageNotPassedError,
    ProductImageUploadError,
)

router = APIRouter(prefix="/admin", tags=["admin"], route_class=DishkaRoute)


def admin_required(controller):
    @wraps(controller)
    async def wrapped_controller(*args, **kwargs):
        config: FromDishka[Config] | None = kwargs.get("config")
        init_data: FromDishka[WebAppUser] | None = kwargs.get("init_data")

        missing_dependencies = []
        if config is None:
            missing_dependencies.append("config")
        if init_data is None:
            missing_dependencies.append("init_data")

        if missing_dependencies:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Admin endpoint {controller.__name__} is missing dependencies: {', '.join(missing_dependencies)}",
            )

        if not config.admin_ids or init_data.id not in config.admin_ids:
            raise HTTPException(status_code=403, detail="Not permitted")
        return await controller(*args, **kwargs)

    return wrapped_controller


@router.get(
    path="/orders",
    response_model=list[OrderRead],
    status_code=status.HTTP_200_OK,
)
@admin_required
async def get_orders(
    init_data: FromDishka[WebAppUser],
    interactor: FromDishka[GetOrdersInteractor],
    config: FromDishka[Config],
    status: OrderStatus | None = None,
):
    return await interactor(status)


@router.patch(
    path="/orders/{order_id}",
    response_model=OrderRead,
    status_code=status.HTTP_200_OK,
)
@admin_required
async def set_order_status(
    payload: SetOrderStatus,
    interactor: FromDishka[SetOrderStatusInteractor],
    init_data: FromDishka[WebAppUser],
    config: FromDishka[Config],
    order_id: int,
) -> Order:
    try:
        order = await interactor(order_id=order_id, status=payload.status)
    except OrderStatusNotChangedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The new status for must differ from current",
        )

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.patch(
    path="/orders/update/{order_id}",
    response_model=OrderRead,
    status_code=status.HTTP_200_OK,
)
@admin_required
async def update_order_status(
    interactor: FromDishka[UpdateOrderStatusInteractor],
    init_data: FromDishka[WebAppUser],
    config: FromDishka[Config],
    order_id: int,
) -> Order:
    try:
        order = await interactor(order_id=order_id)
    except OrderStatusNotChangedError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The new status for must differ from current",
        )

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@router.post(
    path="/products",
    response_model=ProductRead,
    status_code=status.HTTP_200_OK,
)
# @admin_required
async def create_product(
    interactor: FromDishka[CreateProductInteractor],
    config: FromDishka[Config],
    init_data: FromDishka[WebAppUser],
    image_file: UploadFile,
    product_data: str = Form(...),
) -> Product:
    if image_file is None:
        raise HTTPException(status_code=422, detail="Product image is required")

    try:
        payload = ProductSave.model_validate_json(product_data)
    except ValidationError as err:
        raise HTTPException(
            status_code=422, detail=f"Product input data validation error: {err}"
        )

    image_dto = UploadedImage(
        filename=image_file.filename,
        content_type=image_file.content_type,
        file=image_file.file,
    )
    product_dto = CreateProduct(
        description=payload.description,
        name=payload.name,
        weight=payload.weight,
        price=payload.price,
        ingredients=payload.ingredients,
        macros=payload.macros.model_dump(),
        image=image_dto,
    )

    try:
        return await interactor(dto=product_dto)
    except ProductImageNotPassedError:
        raise HTTPException(status_code=422, detail="Product image is required")
    except ProductImageUploadError:
        raise HTTPException(
            status_code=503,
            detail="Product image upload is failed. Please, try again later",
        )
