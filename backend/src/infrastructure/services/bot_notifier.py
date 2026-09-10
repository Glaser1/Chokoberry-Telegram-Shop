from aiogram import Bot

from src.application.interfaces import OrderCreatedNotifier
from src.bot.renderers import render_admin_order_details
from src.config import Config
from src.domain.entities import Order


class TelegramOrderCreatedNotifier(OrderCreatedNotifier):
    def __init__(self, bot: Bot, config: Config):
        self._bot = bot
        self._admin_ids = config.admin_ids or []

    async def notify(self, order: Order) -> None:
        for admin_id in self._admin_ids:
            await self._bot.send_message(
                chat_id=admin_id,
                text=render_admin_order_details(order),
                parse_mode="HTML",
            )
