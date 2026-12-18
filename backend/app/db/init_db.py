from app import models
from app.db.base import Base
from app.db.migrations import (
    migrate_catalog_ownership,
    migrate_user_role_constraint,
)
from app.db.session import engine


def init_db():
    Base.metadata.create_all(bind=engine)
    migrate_catalog_ownership()
    migrate_user_role_constraint()


if __name__ == "__main__":
    init_db()
    print("Database schema initialized and migrations applied.")