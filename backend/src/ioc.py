from collections.abc import AsyncGenerator

from aiogram import Bot
from dishka import AnyOf, Provider, Scope, from_context, provide
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from telegram_webapp_auth.data import WebAppUser

from src.application import interfaces
from src.application.interactors import (
    AddCartItemInteractor,
    AuthenticateTelegramUserInteractor,
    CancelPendingOrderInteractor,
    CreateOrderFromCartInteractor,
    CreateProductInteractor,
    DeleteCartInteractor,
    DeleteCartItemInteractor,
    GetCartInteractor,
    GetOrderByCustomerSnapshotUserIdInteractor,
    GetOrderByIdInteractor,
    GetOrdersInteractor,
    GetProductInteractor,
    GetProductsInteractor,
    GetUserInteractor,
    SetOrderPaymentMethodInteractor,
    SetOrderStatusInteractor,
    UpdateOrderStatusInteractor,
    CreateCategoryInteractor,
)
from src.config import Config
from src.infrastructure.db import new_async_session_maker, new_engine
from src.infrastructure.gateways import (
    CartGateway,
    OrderGateway,
    ProductGateway,
    S3StorageGateway,
    UserGateway,
    CategoryGateway,
)
from src.infrastructure.services import (
    TelegramInitDataExpiredError,
    TelegramInitDataInvalidError,
    TelegramInitDataMissingUserError,
    TelegramInitDataValidator,
    TelegramOrderCreatedNotifier,
)

telegram_authentication_schema = HTTPBearer(auto_error=False)


class AppProvider(Provider):
    @provide(scope=Scope.REQUEST, provides=HTTPAuthorizationCredentials)
    async def get_auth_credentials(
        self,
        request: Request,
    ) -> HTTPAuthorizationCredentials | None:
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
            interfaces.TransactionManagerAsync,
        ]
    ]:
        async with session_maker() as session:
            yield session

    config = from_context(provides=Config, scope=Scope.APP)
    bot = from_context(provides=Bot, scope=Scope.APP)

    user_gateway = provide(
        UserGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.UserReader, interfaces.UserSaver, interfaces.UserUpdater],
    )
    product_gateway = provide(
        ProductGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.ProductReader, interfaces.ProductsReader, interfaces.ProductSaver],
    )

    cart_gateway = provide(
        source=CartGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            interfaces.CartReader,
            interfaces.CartSaver,
            interfaces.CartUpdater,
            interfaces.CartDeleter,
            interfaces.CartItemDeleter,
        ],
    )
    order_gateway = provide(
        source=OrderGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            interfaces.OrderReader,
            interfaces.OrdersReader,
            interfaces.OrderSaver,
            interfaces.OrderDeleter,
            interfaces.OrderStatusUpdater,
            interfaces.OrderStatusSetter,
            interfaces.OrderPaymentMethodSetter,
        ],
    )

    s3_storage_gateway = provide(
        source=S3StorageGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.S3ImageSaver],
    )

    order_created_notifier = provide(
        source=TelegramOrderCreatedNotifier,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.OrderCreatedNotifier],
    )
    category_gateway = provide(
        source=CategoryGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            # interfaces.CategoriesReader,
            interfaces.CategorySaver,
        ],
    )

    get_user_interactor = provide(source=GetUserInteractor, scope=Scope.REQUEST)
    authenticate_telegram_user_interactor = provide(source=AuthenticateTelegramUserInteractor, scope=Scope.REQUEST)

    get_product_interactor = provide(source=GetProductInteractor, scope=Scope.REQUEST)
    get_products_interactor = provide(source=GetProductsInteractor, scope=Scope.REQUEST)
    create_product_interactor = provide(source=CreateProductInteractor, scope=Scope.REQUEST)

    get_cart_interactor = provide(source=GetCartInteractor, scope=Scope.REQUEST)
    add_cart_item_interactor = provide(source=AddCartItemInteractor, scope=Scope.REQUEST)
    delete_cart_interactor = provide(source=DeleteCartInteractor, scope=Scope.REQUEST)
    delete_cart_item_interactor = provide(source=DeleteCartItemInteractor, scope=Scope.REQUEST)

    create_order_interactor = provide(source=CreateOrderFromCartInteractor, scope=Scope.REQUEST)
    get_order_by_id_interactor = provide(source=GetOrderByIdInteractor, scope=Scope.REQUEST)
    get_order_by_customer_snapshot_id = provide(
        source=GetOrderByCustomerSnapshotUserIdInteractor,
        scope=Scope.REQUEST,
    )
    cancel_pending_order_interactor = provide(source=CancelPendingOrderInteractor, scope=Scope.REQUEST)
    get_orders_interactor = provide(source=GetOrdersInteractor, scope=Scope.REQUEST)
    update_order_status_interactor = provide(source=UpdateOrderStatusInteractor, scope=Scope.REQUEST)
    set_order_status_interactor = provide(source=SetOrderStatusInteractor, scope=Scope.REQUEST)
    set_order_payment_method_interactor = provide(source=SetOrderPaymentMethodInteractor, scope=Scope.REQUEST)

    create_category_interactor = provide(source=CreateCategoryInteractor, scope=Scope.REQUEST)
    # get_categories_interactor = provide(source=GetCategoriesInteractor, scope=Scope.REQUEST)

    @provide(scope=Scope.REQUEST)
    async def get_telegram_init_data_validator(
        self,
        config: Config,
    ) -> TelegramInitDataValidator:
        token = config.tg.bot_token

        if not token:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Telegram bot token is not provided",
            )

        return TelegramInitDataValidator(bot_token=token)

    @provide(scope=Scope.REQUEST)
    async def validate_telegram_init_data(
        self,
        request: Request,
        config: Config,
        telegram_init_data_validator: TelegramInitDataValidator,
        auth_cred: HTTPAuthorizationCredentials,
    ) -> WebAppUser:
        if auth_cred is None:
            dev_user_id = request.headers.get(config.auth.dev_tg_user_id_header)

            if config.auth.dev_bypass_enabled and dev_user_id:
                try:
                    tg_user_id = int(dev_user_id)
                except ValueError:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Dev Telegram user id must be an integer",
                    )

                return WebAppUser(
                    id=tg_user_id,
                    first_name=request.headers.get(config.auth.dev_tg_first_name_header, "Dev Admin"),
                    username=request.headers.get(config.auth.dev_tg_username_header),
                )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        try:
            return telegram_init_data_validator.validate(auth_cred.credentials)

        except TelegramInitDataExpiredError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Telegram init data has expired",
            )
        except TelegramInitDataInvalidError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Telegram init data is invalid",
            )
        except TelegramInitDataMissingUserError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Telegram init data does not contain user info",
            )
