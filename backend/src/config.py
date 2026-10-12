from pathlib import Path

from pydantic import BaseModel, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

INFRA_DIR = Path(__file__).resolve().parent.parent.parent / "infra"


class SQLAlchemyConfig(BaseModel):
    poolsize: int = 20
    max_overflow: int = 5
    echo: bool = False


class PostgresConfig(BaseModel):
    host: str = Field(default="localhost")
    port: int = Field(default=5432)
    user: str = Field(default="user")
    password: SecretStr = Field(default=SecretStr("password"))
    name: str = Field(default="db_name")


class TelegramBotConfig(BaseModel):
    bot_token: SecretStr | None = None


class DatabaseConfig(BaseModel):
    pg: PostgresConfig = PostgresConfig()
    sqla: SQLAlchemyConfig = SQLAlchemyConfig()

    @property
    def async_url(self):
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.pg.user,
            password=self.pg.password.get_secret_value(),
            host=self.pg.host,
            port=self.pg.port,
            database=self.pg.name,
        )


class S3Config(BaseModel):
    access_key: str | None = None
    secret_key: str | None = None
    region_name: str | None = None
    bucket_name: str | None = None


class RedisConfig(BaseModel):
    host: str = "localhost"
    port: int = 6379
    password: SecretStr = Field(default=SecretStr("password"))


class AuthConfig(BaseModel):
    dev_bypass_enabled: bool = False
    dev_tg_user_id_header: str = "X-Dev-Tg-User-Id"
    dev_tg_first_name_header: str = "X-Dev-Tg-First-Name"
    dev_tg_username_header: str = "X-Dev-Tg-Username"


class AppConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    base_url: str | None = None
    webhook_path: str | None = None


class Config(BaseSettings):
    db: DatabaseConfig = DatabaseConfig()
    tg: TelegramBotConfig = TelegramBotConfig()
    s3: S3Config = S3Config()
    redis: RedisConfig = RedisConfig()
    auth: AuthConfig = AuthConfig()
    admin_ids: list[int] | None = None
    app: AppConfig = AppConfig()

    model_config = SettingsConfigDict(
        env_file=INFRA_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_nested_delimiter="__",
    )


config = Config()
