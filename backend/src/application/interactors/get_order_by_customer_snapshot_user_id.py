from src.application import interfaces
from src.domain.entities import Order


class GetOrderByCustomerSnapshotUserIdInteractor:
    def __init__(
        self,
        reader: interfaces.OrderReader,
    ) -> None:
        self._reader = reader

    async def __call__(self, customer_snapshot_user_id: int) -> Order | None:
        return await self._reader.get_by_customer_snapshot_user_id(customer_snapshot_user_id)
