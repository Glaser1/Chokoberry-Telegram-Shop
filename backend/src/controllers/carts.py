from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, HTTPException, status
from telegram_webapp_auth.data import WebAppUser

from src.application.dto import (
    AddCartItemCommand,
    DeleteCartCommand,
    DeleteCartItemCommand,
)
from src.application.interactors import (
    AddCartItemInteractor,
    DeleteCartInteractor,
    DeleteCartItemInteractor,
    GetCartInteractor,
    GetUserInteractor,
)
from src.controllers.schema import CartRead, ChangeCartItemRequest
from src.domain.entities import Cart
from src.infrastructure.exceptions import ProductNotFoundError

router = APIRouter(prefix="/cart", tags=["cart"], route_class=DishkaRoute)


@router.post(
    path="/items/",
    response_model=CartRead,
    status_code=status.HTTP_200_OK,
)
async def add_cart_item(
    payload: ChangeCartItemRequest,
    interactor: FromDishka[AddCartItemInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
) -> Cart:
    user = await get_user(init_data.id)

    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    command = AddCartItemCommand(
        user_id=user.id,
        product_id=payload.product_id,
        amount=payload.amount,
    )

    try:
        return await interactor(command)
    except ProductNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product {error.product_id} not found",
        )


@router.get(
    path="",
    response_model=CartRead,
    status_code=status.HTTP_200_OK,
)
async def get_cart(
    interactor: FromDishka[GetCartInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
) -> Cart:
    user = await get_user(init_data.id)

    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    user_id = user.id

    cart = await interactor(user_id)

    if cart is not None:
        return cart

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Cart for user with {user_id} not found.",
    )


@router.delete(
    path="",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_cart(
    get_cart_interactor: FromDishka[GetCartInteractor],
    delete_cart_interactor: FromDishka[DeleteCartInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
) -> None:
    user = await get_user(init_data.id)
    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    cart = await get_cart_interactor(user.id)

    if cart is None or cart.id is None:
        return None

    command = DeleteCartCommand(cart_id=cart.id)
    await delete_cart_interactor(command=command)


@router.delete(
    path="/items/",
    response_model=CartRead,
    status_code=status.HTTP_200_OK,
)
async def delete_item_from_cart(
    payload: ChangeCartItemRequest,
    get_cart_interactor: FromDishka[GetCartInteractor],
    delete_item_cart_interactor: FromDishka[DeleteCartItemInteractor],
    get_user: FromDishka[GetUserInteractor],
    init_data: FromDishka[WebAppUser],
) -> Cart | None:
    user = await get_user(init_data.id)
    if user is None or user.id is None:
        raise HTTPException(status_code=401, detail="User is not authenticated")

    user_id = user.id
    cart = await get_cart_interactor(user_id)

    if cart is None or cart.id is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cart for user with {user_id} not found.",
        )

    command = DeleteCartItemCommand(
        cart_id=cart.id, product_id=payload.product_id, amount=payload.amount
    )
    updated_cart = await delete_item_cart_interactor(command=command)
    if updated_cart is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cart {command.cart_id} with product {command.product_id} not found",
        )
    return updated_cart
