from src.application import interfaces
from src.domain.entities import TgUser


class GetUserInteractor:
    def __init__(
        self,
        trx_manager: interfaces.TransactionManagerAsync,
        user_reader: interfaces.UserReader,
    ):
        self._trx_manager = trx_manager
        self._reader = user_reader

    async def __call__(self, user_id: int) -> TgUser | None:
        return await self._reader.get_by_id(user_id)
