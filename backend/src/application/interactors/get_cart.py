from src.application import interfaces
from src.domain.entities import Cart


class GetCartInteractor:
    def __init__(
        self,
        reader: interfaces.CartReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, user_id: int) -> Cart | None:
        return await self._reader.get(user_id)
