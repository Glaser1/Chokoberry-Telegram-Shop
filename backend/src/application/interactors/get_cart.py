from src.application import interfaces
from src.domain.entities import CartWithId


class GetCartInteractor:
    def __init__(
        self,
        reader: interfaces.CartReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, user_id: int) -> CartWithId | None:
        return await self._reader.get(user_id)
