from src.application import interfaces
from src.application.dto import TelegramAuthDTO
from src.domain.entities import TgUser


class AuthenticateTelegramUserInteractor:
    def __init__(
        self,
        user_reader: interfaces.UserReader,
        user_saver: interfaces.UserSaver,
        user_updater: interfaces.UserUpdater,
        trx_manager: interfaces.TransactionManagerAsync,
    ) -> None:
        self._trx_manager = trx_manager
        self._reader = user_reader
        self._saver = user_saver
        self._updater = user_updater

    async def __call__(self, dto: TelegramAuthDTO) -> TgUser:
        user = await self._reader.get_by_id(dto.tg_user_id)

        if user is None:
            user = TgUser(tg_user_id=dto.tg_user_id, username=dto.username)
            await self._saver.save(user)
            await self._trx_manager.commit()
            return user

        if user.username != dto.username:
            user.username = dto.username
            await self._updater.update(user)
            await self._trx_manager.commit()

        return user
