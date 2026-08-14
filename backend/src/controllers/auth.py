from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, status
from sqlalchemy.ext.asyncio import AsyncSession
from telegram_webapp_auth.data import WebAppUser

from src.application.dto import NewTgUser
from src.application.interactors import GetUserInteractor, NewUserInteractor, UpdateUserInteractor
from src.controllers.schema import UserCreate, UserRead
from src.domain.entities import TgUser

router = APIRouter(prefix="/auth", tags=["Auth"], route_class=DishkaRoute)


def validate_new_user(init_data: WebAppUser) -> NewTgUser:
    user_create = UserCreate.model_validate(init_data)
    return NewTgUser(tg_user_id=user_create.id, username=user_create.username)


@router.post("/telegram", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def auth_tg_user(
    async_session: FromDishka[AsyncSession],
    init_data: FromDishka[WebAppUser],
    get_user_interactor: FromDishka[GetUserInteractor],
    create_user_interactor: FromDishka[NewUserInteractor],
    update_user_interactor: FromDishka[UpdateUserInteractor],
) -> TgUser:
    user_dm: TgUser | None = await get_user_interactor(init_data.id)

    if user_dm:
        user_dto = NewTgUser(tg_user_id=user_dm.tg_user_id, phone=user_dm.phone)
        return await update_user_interactor(user_dto, init_data.username)

    new_user = validate_new_user(init_data)
    return await create_user_interactor(new_user)
