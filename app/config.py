from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "SportShop"
    SECRET_KEY: str = "change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ADMIN_REGISTRATION_PASSWORD: str = "super-admin-password"

    DATABASE_URL: str = "sqlite:///./sportshop.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()