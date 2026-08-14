from src.application import interfaces
from src.application.dto import NewTgUser
from src.domain.entities import TgUser


class UpdateUserInteractor:
    def __init__(
        self,
        updater: interfaces.UserUpdater,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._updater = updater
        self._trx_manager = trx_manager

    async def __call__(self, dto: NewTgUser, username: str) -> TgUser:
        updated_user = TgUser(
            tg_user_id=dto.tg_user_id,
            username=username,
        )
        await self._updater.update(updated_user, username)
        await self._trx_manager.commit()
        return updated_user
