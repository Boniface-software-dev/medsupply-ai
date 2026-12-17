import pytest
from pydantic import ValidationError

from app.core.config import INSECURE_DEFAULT_SECRET, Settings


def test_production_refuses_default_secret():
    with pytest.raises(ValidationError):
        Settings(environment="production", jwt_secret=INSECURE_DEFAULT_SECRET)


def test_production_refuses_short_secret():
    with pytest.raises(ValidationError):
        Settings(environment="production", jwt_secret="short")


def test_production_accepts_strong_secret():
    settings = Settings(environment="production", jwt_secret="x" * 40)
    assert settings.environment == "production"
