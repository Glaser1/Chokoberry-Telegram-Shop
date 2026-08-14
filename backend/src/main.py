from dishka import FromDishka, make_async_container
from dishka.integrations.fastapi import FastapiProvider, inject, setup_dishka
from fastapi import FastAPI, HTTPException, status
from fastapi.concurrency import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import text
from pydantic import BaseModel

from src.config import Config
from src.controllers import auth_router, products_router
from src.ioc import AppProvider


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    print("Application starting up...")
    yield
    # Shutdown logic
    print("Application shutting down...")


class Healthcheck(BaseModel):
    status: str = "OK"


class DBReady(BaseModel):
    status: str = "DB is ready"


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(products_router)

config = Config()
container = make_async_container(
    AppProvider(),
    FastapiProvider(),
    context={
        Config: config,
    },
)
setup_dishka(container, app)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",
    ],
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
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database connection failed: {e}")


@app.get(
    "/health",
    status_code=status.HTTP_200_OK,
    response_model=Healthcheck,
)
async def healthcheck() -> dict[str, str]:
    return {"status": "OK"}
