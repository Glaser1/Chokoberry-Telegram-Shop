from src.application import interfaces
from src.domain.entities import TgUser


class GetUserInteractor:
    def __init__(
        self,
        reader: interfaces.UserReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, user_id: int) -> TgUser | None:
        return await self._reader.get_by_id(user_id)

