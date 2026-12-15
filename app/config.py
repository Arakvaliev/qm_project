from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "QM Project"
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ADMIN_REGISTRATION_PASSWORD: str = "aaa"

    DATABASE_URL: str = "sqlite:///./sportshop.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
