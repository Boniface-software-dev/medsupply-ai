from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_DEFAULT_SECRET = "dev-only-insecure-secret-change-me"


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or a .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "MedSupply AI"
    app_version: str = "0.1.0"
    environment: str = "development"  # development | test | production
    database_url: str = "sqlite:///./medsupply.db"
    jwt_secret: str = INSECURE_DEFAULT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    bcrypt_rounds: int = 12
    cors_origins: list[str] = ["http://localhost:5173"]

    # Gemini
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-4-hydrogen"

    @model_validator(mode="after")
    def _guard_production_secrets(self):
        if self.environment == "production":
            if self.jwt_secret == INSECURE_DEFAULT_SECRET or len(self.jwt_secret) < 32:
                raise ValueError(
                    "JWT_SECRET must be set to a random value of at least 32 characters in production"
                )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
