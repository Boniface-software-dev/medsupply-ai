import os
import sys

from sqlalchemy import select

from app.db.session import get_db
from app.models.user import User
from app.core.security import hash_password


email = os.environ.get("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
full_name = os.environ.get("BOOTSTRAP_ADMIN_NAME", "").strip()
password = os.environ.get("BOOTSTRAP_ADMIN_PASSWORD", "")

if not email or not full_name or not password:
    print("Admin bootstrap failed: required environment variables are missing.")
    sys.exit(1)

if len(password) < 12:
    print("Admin bootstrap failed: password must be at least 12 characters.")
    sys.exit(1)

db_generator = get_db()
db = next(db_generator)

try:
    existing = db.scalar(select(User).where(User.email == email))

    if existing:
        print("Admin account already exists. No changes made.")
        sys.exit(0)

    user = User(
        email=email,
        full_name=full_name,
        hashed_password=hash_password(password),
        role="admin",
        is_active=True,
    )

    db.add(user)
    db.commit()
    print("Admin account created successfully.")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
