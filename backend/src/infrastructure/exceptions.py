from telegram_webapp_auth.errors import ExpiredInitDataError, InvalidInitDataError


class CustomPhoneNumberError(Exception):
    def __init__(self, phone_number: str):
        self.phone_number = phone_number
        super().__init__(f"Incorrect phone number {phone_number}")


class ProductNotFoundError(Exception):
    def __init__(self, product_id: int):
        self.product_id = product_id
        super().__init__(f"Product {product_id} not found")


class ProductImageNotPassedError(Exception):
    def __init__(self, product_name: str):
        self.product_name = product_name
        super().__init__(f"Image for product {product_name!r} was not passed")


class ProductImageUploadError(Exception):
    def __init__(self, product_name: str):
        self.product_name = product_name
        super().__init__(f"Image for product {product_name!r} s3 upload failed")


class CartNotFoundError(Exception):
    def __init__(self, user_id: int):
        self.user_id = user_id
        super().__init__(f"Cart of User: {user_id} not found")


class OrderAccessDeniedError(Exception):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Access to order {order_id} is denied")


class OrderPaymentMethodChangeForbiddenError(Exception):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Payment method of order {order_id} cannot be changed")


class OrderStatusNotChangedError(Exception):
    def __init__(self, order_id: int, status):
        self.order_id = order_id
        super().__init__(f"Status '{status}' for order {order_id} is equal to the current one")


class OrderCancellationForbiddenError(Exception):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Order {self.order_id} cancellation is forbidden")


class OrderNotFoundError(Exception):
    def __init__(self, order_id: int):
        self.order_id = order_id
        super().__init__(f"Order {self.order_id} not found")


class TelegramInitDataInvalidError(InvalidInitDataError):
    pass


class TelegramInitDataExpiredError(ExpiredInitDataError):
    pass


class TelegramInitDataMissingUserError(Exception):
    pass
