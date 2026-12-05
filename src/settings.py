from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    database_url: str
    port: int = 8080

    model_config = SettingsConfigDict(env_file=BASE_DIR.parent / ".env")


settings = Settings()
