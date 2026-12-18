"""Small idempotent schema upgrades for existing databases."""

from sqlalchemy import inspect, text

from app.db.session import engine


def migrate_catalog_ownership() -> None:
    """Add nullable ownership columns without changing existing records."""

    with engine.begin() as connection:
        inspector = inspect(connection)

        for table in ("products", "warehouses"):
            existing_columns = {
                column["name"] for column in inspector.get_columns(table)
            }

            if "created_by_id" not in existing_columns:
                connection.execute(
                    text(
                        f"""
                        ALTER TABLE {table}
                        ADD COLUMN created_by_id INTEGER
                        REFERENCES users(id) ON DELETE SET NULL
                        """
                    )
                )