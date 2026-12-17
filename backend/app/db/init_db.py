"""Create the schema directly from the models.

Development convenience only. Production schema changes will go through Alembic
migrations (see docs/roadmap-72h.md).
"""

from app import models  # noqa: F401  (registers all models on Base.metadata)
from app.db.base import Base
from app.db.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("Database schema created.")
