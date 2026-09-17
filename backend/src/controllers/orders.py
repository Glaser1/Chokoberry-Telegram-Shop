from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, HTTPException, status
from telegram_webapp_auth.data import WebAppUser

from src.application.dto import CancelOrderCommand, CreateOrderCommand
from src.application.interactors import (
    CancelPendingOrderInteractor,
    CreateOrderFromCartInteractor,
    GetOrderByIdInteractor,
    GetUserInteractor,
    SetOrderPaymentMethodInteractor,
)
from src.controllers.schema import CreateOrderRequest, OrderRead, SetOrderPaymentMethod
from src.domain.entities import Order
from src.infrastructure.exceptions import (
    CartNotFoundError,
    OrderAccessDeniedError,
    OrderCancellationForbiddenError,
    OrderNotFoundError,
    OrderPaymentMethodChangeForbiddenError,
    ProductNotFoundError,
)

router = APIRouter(prefix="/orders", tags=["orders"], route_class=DishkaRoute)


@router.post(
    path="",
    response_model=OrderRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_order(
    payload: CreateOrderRequest,
    interactor: FromDishka[CreateOrderFromCartInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
) -> Order | None:
    user = await get_user(init_data.id)

    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    command = CreateOrderCommand(
        user_id=user.id,
        username=init_data.username,
        customer_snapshot_user_id=user.tg_user_id,
        customer_name=init_data.first_name,
        customer_phone=payload.customer_phone,
        address=payload.address,
        comment=payload.comment,
        payment_method=payload.payment_method,
    )
    try:
        return await interactor(command)
    except CartNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=f"Cart of User: {error.user_id} not found",
        )
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Couldn't create an order with product {error.product_id}: not found",
        )


@router.get(path="/{order_id}", response_model=OrderRead, status_code=status.HTTP_200_OK)
async def get_order_by_id(
    interactor: FromDishka[GetOrderByIdInteractor],
    order_id: int,
    init_data: FromDishka[WebAppUser],
):
    order = await interactor(order_id)

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Couldn't find the order with {order_id}",
        )

    return order


@router.patch(
    path="/{order_id}/payment-method",
    response_model=OrderRead,
    status_code=status.HTTP_200_OK,
)
async def set_order_payment_method(
    payload: SetOrderPaymentMethod,
    interactor: FromDishka[SetOrderPaymentMethodInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
    order_id: int,
) -> Order:
    user = await get_user(init_data.id)

    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    try:
        order = await interactor(order_id=order_id, user_id=user.id, payment_method=payload.payment_method)
    except OrderAccessDeniedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Order does not belong to current user",
        )
    except OrderPaymentMethodChangeForbiddenError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Payment method cannot be changed for completed or cancelled order",
        )

    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    return order


@router.delete(
    path="/{order_id}/delete",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def cancel_order(
    cancel_pending_order: FromDishka[CancelPendingOrderInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
    order_id: int,
) -> None:
    user = await get_user(init_data.id)
    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    command = CancelOrderCommand(order_id=order_id, tg_user_id=user.tg_user_id)

    try:
        await cancel_pending_order(command=command)
    except OrderNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    except OrderAccessDeniedError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Order does not belong to current user",
        )
    except OrderCancellationForbiddenError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Order cancellation is forbidden")
