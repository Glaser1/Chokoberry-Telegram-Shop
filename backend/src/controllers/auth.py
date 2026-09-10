from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, status
from telegram_webapp_auth.data import WebAppUser

from src.application.dto import TelegramAuthDTO
from src.application.interactors import (
    AuthenticateTelegramUserInteractor,
)
from src.controllers.schema import UserRead
from src.domain.entities import TgUser

router = APIRouter(prefix="/auth", tags=["Auth"], route_class=DishkaRoute)


@router.post("/telegram", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def auth_tg_user(
    init_data: FromDishka[WebAppUser],
    authenticate_telegram_user_interactor: FromDishka[
        AuthenticateTelegramUserInteractor
    ],
) -> TgUser:
    dto = TelegramAuthDTO(
        tg_user_id=init_data.id,
        username=init_data.username,
    )
    return await authenticate_telegram_user_interactor(dto)
