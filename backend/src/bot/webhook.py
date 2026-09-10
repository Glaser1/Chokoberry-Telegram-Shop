import asyncio
import sys

from aiogram import Bot

from src.config import config
from src.infrastructure import logger


async def set_webhook() -> None:
    bot = Bot(token=config.tg.bot_token.get_secret_value())

    try:
        webhook_info = await bot.get_webhook_info()
        webhook_url = f"{config.app.base_url}{config.app.webhook_path}"

        if webhook_info.url != webhook_url:
            logger.info("Setting Telegram webhook: url=%s", webhook_url)
            await bot.set_webhook(
                url=webhook_url,
                drop_pending_updates=True,
            )
            webhook_info = await bot.get_webhook_info()
            
        logger.info(
            "Telegram webhook configured: url=%s pending_update_count=%s last_error_date=%s last_error_message=%s",
            webhook_info.url,
            webhook_info.pending_update_count,
            webhook_info.last_error_date,
            webhook_info.last_error_message,
            )
    finally:
        await bot.session.close()


async def delete_webhook() -> None:
    bot = Bot(token=config.tg.bot_token.get_secret_value())

    try:
        logger.info("Deleting Telegram webhook")
        await bot.delete_webhook(drop_pending_updates=True)

        webhook_info = await bot.get_webhook_info()
        logger.info(
            "Telegram webhook deleted: url=%s pending_update_count=%s last_error_date=%s last_error_message=%s",
            webhook_info.url,
            webhook_info.pending_update_count,
            webhook_info.last_error_date,
            webhook_info.last_error_message,
        )
    finally:
        await bot.session.close()


async def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else None

    if command == "set":
        await set_webhook()
        return

    if command == "delete":
        await delete_webhook()
        return

    raise SystemExit("Usage: python -m src.bot.webhook [set|delete]")


if __name__ == "__main__":
    asyncio.run(main())
