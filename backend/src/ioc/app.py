from collections.abc import AsyncGenerator
from datetime import timedelta

from dishka import AnyOf, Provider, Scope, from_context, provide
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import SecretStr
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from telegram_webapp_auth.auth import TelegramAuthenticator, generate_secret_key
from telegram_webapp_auth.data import WebAppUser
from telegram_webapp_auth.errors import ExpiredInitDataError, InvalidInitDataError

from src.application import interfaces
from src.application.interactors import (
    GetUserInteractor,
    NewUserInteractor,
    UpdateUserInteractor,
    GetProductInteractor,
    GetProductsInteractor,
)
from src.application.interfaces import TransactionManagerAsync
from src.config import Config
from src.infrastructure.db import new_async_session_maker, new_engine
from src.infrastructure.gateways import UserGateway, ProductGateway

telegram_authentication_schema = HTTPBearer()


class AppProvider(Provider):
    @provide(scope=Scope.REQUEST, provides=HTTPAuthorizationCredentials)
    async def get_auth_credentials(
        self,
        request: Request,
    ) -> HTTPAuthorizationCredentials:
        return await telegram_authentication_schema(request)

    @provide(scope=Scope.APP)
    async def get_engine(self, config: Config) -> AsyncGenerator[AsyncEngine]:
        engine = new_engine(config.db)
        yield engine
        await engine.dispose()

    @provide(scope=Scope.APP)
    def get_session_maker(self, engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
        return new_async_session_maker(engine)

    @provide(scope=Scope.REQUEST)
    async def get_session(
        self, session_maker: async_sessionmaker[AsyncSession]
    ) -> AsyncGenerator[
        AnyOf[
            AsyncSession,
            TransactionManagerAsync,
        ]
    ]:
        async with session_maker() as session:
            yield session

    config = from_context(provides=Config, scope=Scope.APP)

    user_gateway = provide(
        UserGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.UserReader, interfaces.UserSaver, interfaces.UserUpdater],
    )
    product_gateway = provide(
        ProductGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.ProductReader, interfaces.ProductsReader],
    )

    get_user_interactor = provide(GetUserInteractor, scope=Scope.REQUEST)
    create_new_user_interactor = provide(NewUserInteractor, scope=Scope.REQUEST)
    update_new_user_interactor = provide(UpdateUserInteractor, scope=Scope.REQUEST)

    get_product_interactor = provide(source=GetProductInteractor, scope=Scope.REQUEST)
    get_products_interactor = provide(source=GetProductsInteractor, scope=Scope.REQUEST)

    @provide(scope=Scope.REQUEST)
    async def get_telegram_authenticator(self, config: Config) -> TelegramAuthenticator:
        token: SecretStr | None = config.tg.bot_token

        if not token:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Telegram bot token is not configured",
            )

        secret_key = generate_secret_key(token.get_secret_value())
        return TelegramAuthenticator(secret_key)

    @provide(scope=Scope.REQUEST)
    async def validate_telegram_init_data(
        self,
        telegram_authenticator: TelegramAuthenticator,
        auth_cred: HTTPAuthorizationCredentials,
    ) -> WebAppUser:
        try:
            init_data = telegram_authenticator.validate(
                init_data=auth_cred.credentials,
                expr_in=timedelta(minutes=60),
            )
        except ExpiredInitDataError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Telegram init data has expired")
        except InvalidInitDataError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Telegram init data is invalid")

        if init_data.user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Telegram init data does not contain user info",
            )
        return init_data.user
