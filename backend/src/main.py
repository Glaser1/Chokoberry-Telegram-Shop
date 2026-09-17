import typing

import uvicorn
from aiogram import Bot
from aiogram.types import Update
from dishka import FromDishka, make_async_container
from dishka.integrations.fastapi import FastapiProvider, inject, setup_dishka
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.concurrency import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import text

from src.bot import create_bot
from src.config import Config, S3Config, config
from src.controllers import (
    admin_router,
    auth_router,
    carts_router,
    orders_router,
    products_router,
)
from src.infrastructure import logger
from src.ioc import AppProvider


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("Application starting up")

    try:
        await dp.emit_startup(bot=bot)

        yield
    finally:
        # Shutdown logic

        await dp.emit_shutdown(bot=bot)
        await bot.session.close()

    logger.info("Application shutting down")


class Healthcheck(BaseModel):
    status: str = "OK"


class DBReady(BaseModel):
    status: str = "DB is ready"


app = FastAPI(lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")


app.include_router(auth_router, prefix="/api")
app.include_router(products_router, prefix="/api")
app.include_router(carts_router, prefix="/api")
app.include_router(orders_router, prefix="/api")
app.include_router(admin_router, prefix="/api")

bot, dp = create_bot(config)

container = make_async_container(
    AppProvider(),
    FastapiProvider(),
    context={
        Config: config,
        S3Config: config.s3,
        Bot: bot,
    },
)
setup_dishka(container, app)


app.add_middleware(
    typing.cast(typing.Any, CORSMiddleware),
    allow_origins=["127.0.0.1", "loclahost", "94.103.85.139", "https://chokoberry.bounceme.net"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get(
    "/ready",
    status_code=status.HTTP_200_OK,
    response_model=DBReady,
)
@inject
async def db_ready(async_session: FromDishka[AsyncSession]) -> dict[str, str]:
    try:
        await async_session.execute(text("SELECT 1"))
        return {"status": "DB is ready"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {e}",
        )


@app.get(
    "/health",
    status_code=status.HTTP_200_OK,
    response_model=Healthcheck,
)
async def healthcheck() -> dict[str, str]:
    return {"status": "OK"}


@app.post(config.app.webhook_path)
async def telegram_webhook(request: Request):
    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    return await dp.feed_update(bot=bot, update=update)


if __name__ == "__main__":
    uvicorn.run(
        app=app,
        host=config.app.host,
        port=config.app.port,
    )
