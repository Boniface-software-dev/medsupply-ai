import os

# Must be set before the app is imported: fast password hashing in tests only.
os.environ.setdefault("BCRYPT_ROUNDS", "4")
os.environ.setdefault("ENVIRONMENT", "test")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import models  # noqa: E402,F401
from app.core.security import hash_password  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models.user import User  # noqa: E402

PASSWORD = "Password123!"
ROLES = ["admin", "warehouse_manager", "procurement_officer", "viewer", "demo"]

def email_for(role: str) -> str:
    return f"{role}@medsupply.test"


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    db = factory()
    for role in ROLES:
        db.add(
            User(
                email=email_for(role),
                full_name=role.replace("_", " ").title(),
                hashed_password=hash_password(PASSWORD),
                role=role,
            )
        )
    db.commit()
    db.close()

    yield factory
    engine.dispose()


@pytest.fixture
def client(session_factory):
    app = create_app()

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


def auth_headers(client, role: str) -> dict[str, str]:
    response = client.post(
        "/api/auth/login",
        data={"username": email_for(role), "password": PASSWORD},
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
