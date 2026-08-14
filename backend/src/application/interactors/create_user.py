from src.application import interfaces
from src.application.dto import NewTgUser
from src.domain.entities import TgUser


class NewUserInteractor:
    def __init__(
        self,
        trx_manager: interfaces.TransactionManagerAsync,
        user_saver: interfaces.UserSaver,
    ) -> None:
        self._trx_manager = trx_manager
        self._saver = user_saver

    async def __call__(self, dto: NewTgUser) -> TgUser:
        new_user = TgUser(
            tg_user_id=dto.tg_user_id,
            username=dto.username,
        )
        await self._saver.save(new_user)
        await self._trx_manager.commit()
        return new_user
