from collections.abc import AsyncGenerator

from dishka import AnyOf, Provider, Scope, from_context, provide
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from src.application import interfaces
from src.application.interactors import (
    CreateCategoryInteractor,
    CreateProductInteractor,
    GetCategoriesInteractor,
    GetOrderByIdInteractor,
    GetOrdersInteractor,
    GetProductsInteractor,
    GetUserInteractor,
    SetOrderStatusInteractor,
    UpdateOrderStatusInteractor,
    UpdateProductInteractor,
)
from src.config import Config
from src.infrastructure.db import new_async_session_maker, new_engine
from src.infrastructure.gateways import CategoryGateway, OrderGateway, ProductGateway, S3StorageGateway, UserGateway


class BotProvider(Provider):
    config = from_context(provides=Config, scope=Scope.APP)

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

    order_gateway = provide(
        source=OrderGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            interfaces.OrderReader,
            interfaces.OrdersReader,
            interfaces.OrderStatusUpdater,
            interfaces.OrderStatusSetter,
        ],
    )

    user_gateway = provide(
        source=UserGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.UserReader],
    )

    product_gateway = provide(
        source=ProductGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[
            interfaces.ProductSaver, interfaces.ProductUpdater, interfaces.ProductReader, interfaces.ProductsReader
        ],
    )
    s3_storage_gateway = provide(
        source=S3StorageGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.S3ImageSaver],
    )
    category_gateway = provide(
        source=CategoryGateway,
        scope=Scope.REQUEST,
        provides=AnyOf[interfaces.CategoriesReader, interfaces.CategorySaver],
    )
    get_orders_interactor = provide(source=GetOrdersInteractor, scope=Scope.REQUEST)
    get_order_by_id_interactor = provide(source=GetOrderByIdInteractor, scope=Scope.REQUEST)
    update_order_status_interactor = provide(source=UpdateOrderStatusInteractor, scope=Scope.REQUEST)
    set_order_status_interactor = provide(source=SetOrderStatusInteractor, scope=Scope.REQUEST)
    get_user_interactor = provide(source=GetUserInteractor, scope=Scope.REQUEST)
    create_product_interactor = provide(source=CreateProductInteractor, scope=Scope.REQUEST)
    get_products_interactor = provide(source=GetProductsInteractor, scope=Scope.REQUEST)
    update_product_interactor = provide(source=UpdateProductInteractor, scope=Scope.REQUEST)

    create_category_interactor = provide(source=CreateCategoryInteractor, scope=Scope.REQUEST)
    get_categories_interactor = provide(source=GetCategoriesInteractor, scope=Scope.REQUEST)
