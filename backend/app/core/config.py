from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    PROJECT_NAME: str = "Credit Scoring API"
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    DATABASE_URL: str = "postgresql+psycopg://credit_user:credit_pass@db:5432/credit_db"

    JWT_SECRET_KEY: str = Field(default="change_me_super_secret", min_length=16)
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    CORS_ALLOW_ORIGIN_REGEX: str = r"https://.*\.trycloudflare\.com"

    MODEL_PATH: str = "/app/app/ml/artifacts/credit_model.joblib"
    DECISION_THRESH_APPROVE: float = 0.08
    DECISION_THRESH_MANUAL: float = 0.20

    UPLOAD_DIR: str = "/app/uploads"

    @property
    def upload_path(self) -> Path:
        return Path(self.UPLOAD_DIR)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
