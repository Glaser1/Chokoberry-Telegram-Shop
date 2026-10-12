from src.application import interfaces
from src.application.dto import CreateProduct
from src.domain.entities import Product, UploadedImage
from src.infrastructure.exceptions import (
    ProductImageNotPassedError,
    ProductImageUploadError,
)


class CreateProductInteractor:
    def __init__(
        self,
        trx_manager: interfaces.TransactionManagerAsync,
        product_saver: interfaces.ProductSaver,
        s3_image_saver: interfaces.S3ImageSaver,
    ):
        self._product_saver = product_saver
        self._s3_image_saver = s3_image_saver
        self._trx_manager = trx_manager

    async def __call__(self, dto: CreateProduct) -> Product:
        if dto.image is None:
            raise ProductImageNotPassedError(dto.name)

        uploaded_image = UploadedImage(
            file=dto.image.file,
            filename=dto.image.filename,
            content_type=dto.image.content_type,
        )
        try:
            s3_key = await self._s3_image_saver.save(uploaded_image)
        except Exception:
            raise ProductImageUploadError(dto.name)

        new_product = Product(
            name=dto.name,
            price=dto.price,
            ingredients=dto.ingredients,
            description=dto.description,
            weight=dto.weight,
            macros=dto.macros,
            image_url=s3_key,
            category_id=dto.category_id,
        )

        saved_product = await self._product_saver.save(new_product)
        await self._trx_manager.commit()

        return Product(
            id=saved_product.id,
            name=saved_product.name,
            description=saved_product.description,
            weight=saved_product.weight,
            price=saved_product.price,
            ingredients=saved_product.ingredients,
            macros=saved_product.macros,
            image_url=saved_product.image_url,
            category_title=saved_product.category_title,
            category_id=saved_product.category_id,
        )
