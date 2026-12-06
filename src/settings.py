from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    secret_key: str
    database_url: str
    port: int = 8080
    seed_username: str | None = None
    seed_password: str | None = None

    s3_region_name: str
    s3_bucket: str
    s3_endpoint_url: str | None = None
    aws_access_key_id: str
    aws_secret_access_key: str

    model_config = SettingsConfigDict(
        env_file=BASE_DIR.parent / ".env",
        env_ignore_empty=True
    )


settings = Settings()
