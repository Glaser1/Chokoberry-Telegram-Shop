from src.application import interfaces
from src.application.dto import UpdateProduct
from src.domain.entities import Product, UploadedImage
from src.infrastructure.exceptions import ProductImageUploadError, ProductNotFoundError


class UpdateProductInteractor:
    def __init__(
        self,
        updater: interfaces.ProductUpdater,
        reader: interfaces.ProductReader,
        trx_manager: interfaces.TransactionManagerAsync,
        s3_image_saver: interfaces.S3ImageSaver,
    ) -> None:
        self._updater = updater
        self._reader = reader
        self._trx_manager = trx_manager
        self._s3_image_saver = s3_image_saver

    async def __call__(self, dto: UpdateProduct) -> Product | None:
        product = await self._reader.get_by_id(dto.product_id)

        if not product:
            raise ProductNotFoundError

        s3_key = None

        if dto.image:
            try:
                uploaded_image = UploadedImage(
                    file=dto.image.file,
                    filename=dto.image.filename,
                    content_type=dto.image.content_type,
                )
                s3_key = await self._s3_image_saver.save(uploaded_image)

            except Exception:
                raise ProductImageUploadError(product.name)

        product_to_update = Product(
            id=dto.product_id,
            name=dto.name or product.name,
            description=dto.description or product.description,
            price=dto.price or product.price,
            ingredients=dto.ingredients or product.ingredients,
            weight=dto.weight or product.weight,
            macros=dto.macros or product.macros,
            image_url=s3_key or product.image_url,
            category_id=dto.category_id or product.category_id,
        )
        updated_product = await self._updater.update(product_to_update)
        await self._trx_manager.commit()
        return (
            Product(
                id=updated_product.id,
                name=updated_product.name,
                description=updated_product.description,
                weight=updated_product.weight,
                price=updated_product.price,
                ingredients=updated_product.ingredients,
                macros=updated_product.macros,
                image_url=updated_product.image_url,
                category_title=updated_product.category_title
            )
            if updated_product
            else None
        )
