from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    ADMIN_REGISTRATION_PASSWORD: str

    DATABASE_URL: str = "sqlite:///./sportshop.db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
