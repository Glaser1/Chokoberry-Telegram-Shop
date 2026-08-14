from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dto import NewCart, NewCartItem, UpdateCart, CartWithIdDTO
from src.application.interactors import (
    GetCartInteractor,
    NewCartInteractor,
    UpdateCartInteractor,
    DeleteCartInteractor,
    DeleteCartItemInteractor,
)
from src.controllers.schema import CartRead
from src.domain.entities import CartWithId

router = APIRouter(prefix="/cart", tags=["cart"], route_class=DishkaRoute)


@router.patch(path="/cart/items/{item_id}", response_model=CartRead, status_code=status.HTTP_201_CREATED)
async def update_cart(
    async_session: FromDishka[AsyncSession],
    create_interactor: FromDishka[NewCartInteractor],
    get_interactor: FromDishka[GetCartInteractor],
    update_interactor: FromDishka[UpdateCartInteractor],
    user_id: int,
    product_id: int,
) -> None:
    cart = await get_interactor(user_id)

    if cart is not None:
        cart_to_update = UpdateCart(
            id=cart.id,
            user_id=cart.user_id,
            cart_items=[NewCartItem(product_id=item.product_id, amount=item.amount) for item in cart.cart_items],
        )
        await update_interactor(cart_to_update, product_id)
        return

    new_cart = NewCart(
        user_id=user_id,
        cart_items=[
            NewCartItem(
                product_id=product_id,
            )
        ],
    )
    await create_interactor(new_cart)


@router.get(
    path="",
    response_model=CartRead,
    status_code=status.HTTP_200_OK,
)
async def get_cart(
    async_session: FromDishka[AsyncSession],
    interactor: FromDishka[GetCartInteractor],
    user_id: int,
) -> CartWithId:
    cart = await interactor(user_id)

    if cart is not None:
        return cart

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Cart for user with {user_id} not found.",
    )


@router.delete(
    path="/items/{item_id}/",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_cart_item_id(
    async_session: FromDishka[AsyncSession],
    get_cart_interactor: FromDishka[GetCartInteractor],
    delete_cart_item_interactor: FromDishka[DeleteCartItemInteractor],
    user_id: int,
    item_id: int,
):
    cart = await get_cart_interactor(user_id)

    if not cart:
        return None

    cart_to_delete_from = CartWithIdDTO(
        id=cart.id,
        user_id=cart.user_id,
        cart_items=[NewCartItem(product_id=item.product_id, amount=item.amount) for item in cart.cart_items],
    )
    await delete_cart_item_interactor(cart_to_delete_from, item_id)


@router.delete(
    path="",
    response_model=CartRead,
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_cart(
    async_session: FromDishka[AsyncSession],
    get_cart_interactor: FromDishka[GetCartInteractor],
    delete_cart_interactor: FromDishka[DeleteCartInteractor],
    user_id: int,
) -> CartWithId:
    cart = await get_cart_interactor(user_id)

    if cart is not None:
        cart_to_delete_dto = CartWithIdDTO(
            id=cart.id,
            user_id=cart.user_id,
            cart_items=[NewCartItem(product_id=item.product_id) for item in cart.cart_items],
        )
        await delete_cart_interactor(cart_to_delete_dto)

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Cart for user with {user_id} not found.",
    )
