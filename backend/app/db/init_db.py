"""Initialize the schema and apply safe, idempotent upgrades."""

from app import models  # noqa: F401
from app.db.base import Base
from app.db.migrations import migrate_catalog_ownership
from app.db.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    migrate_catalog_ownership()


if __name__ == "__main__":
    init_db()
    print("Database schema initialized and migrations applied.")