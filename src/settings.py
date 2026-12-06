from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    debug: bool = False
    secret_key: str
    database_url: str
    port: int = 8080
    seed_username: str | None = None
    seed_password: str | None = None

    model_config = SettingsConfigDict(
        env_file=BASE_DIR.parent / ".env",
        env_ignore_empty=True
    )


settings = Settings()
