from datetime import timedelta

from pydantic import SecretStr
from telegram_webapp_auth.auth import TelegramAuthenticator, generate_secret_key
from telegram_webapp_auth.data import WebAppUser
from telegram_webapp_auth.errors import ExpiredInitDataError, InvalidInitDataError

from src.infrastructure.exceptions import (
    TelegramInitDataExpiredError,
    TelegramInitDataInvalidError,
    TelegramInitDataMissingUserError,
)


class TelegramInitDataValidator:
    def __init__(
        self,
        bot_token: SecretStr,
        expires_in: timedelta = timedelta(minutes=60),
    ) -> None:
        secret_key = generate_secret_key(bot_token.get_secret_value())
        self._authenticator = TelegramAuthenticator(secret_key)
        self._expires_on = expires_in

    def validate(self, init_data: str) -> WebAppUser:
        try:
            validated_init_data = self._authenticator.validate(
                init_data=init_data,
                expr_in=timedelta(minutes=60),
            )

        except ExpiredInitDataError as exc:
            raise TelegramInitDataExpiredError from exc
        except InvalidInitDataError as exc:
            raise TelegramInitDataInvalidError from exc

        if validated_init_data.user is None:
            raise TelegramInitDataMissingUserError

        return validated_init_data.user
