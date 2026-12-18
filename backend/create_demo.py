
import os
import sys

from sqlalchemy import select

from app.db.session import get_db
from app.models.user import User
from app.core.security import hash_password


email = os.environ.get("DEMO_EMAIL", "").strip().lower()
full_name = os.environ.get("DEMO_NAME", "").strip()
password = os.environ.get("DEMO_PASSWORD", "")

if not email or not full_name or not password:
    print("Demo bootstrap failed: required environment variables are missing.")
    sys.exit(1)

if len(password) < 16:
    print("Demo bootstrap failed: password must be at least 16 characters.")
    sys.exit(1)

db_generator = get_db()
db = next(db_generator)

try:
    existing = db.scalar(select(User).where(User.email == email))

    if existing:
        if existing.role != "demo":
            print("Refusing to modify an account that is not a demo account.")
            sys.exit(1)

        existing.hashed_password = hash_password(password)
        existing.full_name = full_name
        existing.is_active = True

        print("Existing demo account password updated.")

    else:
        user = User(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(password),
            role="demo",
            is_active=True,
        )
        db.add(user)
        print("New demo account prepared.")

    db.commit()
    print("Recruiter demo account is ready.")
    print(f"Email: {email}")
    print("Role: demo")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
