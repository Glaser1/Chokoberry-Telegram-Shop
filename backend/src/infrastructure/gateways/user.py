from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces import UserReader, UserSaver, UserUpdater
from src.domain.entities import TgUser
from src.infrastructure import models


class UserGateway(
    UserReader,
    UserSaver,
    UserUpdater,
):
    def __init__(self, session: AsyncSession):
        self._session = session

    @staticmethod
    def _to_domain(user: models.TgUser) -> TgUser:
        return TgUser(
            id=user.id,
            tg_user_id=user.tg_user_id,
            username=user.username,
            phone=user.phone,
        )

    async def get_by_id(self, user_id: int) -> TgUser | None:
        stmt = select(models.TgUser).where(models.TgUser.tg_user_id == user_id)
        result = await self._session.execute(stmt)
        user = result.scalars().first()

        if not user:
            return None

        return self._to_domain(user)

    async def save(self, user: TgUser) -> None:
        user_model = models.TgUser(
            tg_user_id=user.tg_user_id, username=user.username, phone=user.phone
        )
        self._session.add(user_model)

    async def update(self, user: TgUser) -> None:
        stmt = select(models.TgUser).where(models.TgUser.tg_user_id == user.tg_user_id)
        result = await self._session.execute(stmt)
        user_obj = result.scalars().first()

        if user_obj:
            user_obj.username = user.username
