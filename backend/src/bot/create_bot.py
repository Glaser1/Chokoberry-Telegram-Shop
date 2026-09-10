import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import Redis, RedisStorage
from dishka import make_async_container
from dishka.integrations.aiogram import (
    AiogramProvider,
    setup_dishka,
)

from src.bot.ioc import BotProvider
from src.bot.routers import admin_orders, admin_products, start_router
from src.config import Config, S3Config


def create_bot(config: Config):
    bot = Bot(token=config.tg.bot_token.get_secret_value())
    redis = Redis(
        host=config.redis.host,
        port=config.redis.port,
        db=0,
        password=config.redis.password.get_secret_value(),
    )
    storage = RedisStorage(
        redis=redis,
        state_ttl=86400,
        data_ttl=86400,
    )
    dp = Dispatcher(storage=storage)
    dp.include_routers(admin_orders, admin_products, start_router)
    container = make_async_container(
        BotProvider(),
        AiogramProvider(),
        context={
            Config: config,
            S3Config: config.s3,
            Bot: bot,
        },
    )

    setup_dishka(
        container=container,
        router=dp,
        auto_inject=True,
    )
    # setup_dishka(

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    dp.shutdown.register(container.close)
    dp.shutdown.register(redis.close)

    return bot, dp
