from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "QM Project"  # noqa: S105
    SECRET_KEY: str = "change-me-in-production"  # noqa: S105
    ALGORITHM: str = "HS256"  # noqa: S105
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # noqa: S105
    ADMIN_REGISTRATION_PASSWORD: str = "aaa"  # noqa: S105

    DATABASE_URL: str = "sqlite:///./sportshop.db"  # noqa: S105

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
