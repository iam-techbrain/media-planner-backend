from sqlalchemy.orm import Session

from app import models
from app.database import Base, SessionLocal, engine
from app.utils import hash_password

# ==========================
# 🔹 DEVELOPER SEEDS
# ==========================
DEVELOPER_SEEDS = [
    {
        "name": "Developer Admin",
        "email": "dev@mediaplanner.com",
        "password": "dev12345",
    },
]

# ==========================
# 🔹 USER SEEDS (1 Admin + 1 Client)
# ==========================
USER_SEEDS = [
    {
        "name": "admin",
        "email": "admin@gmail.com",
        "password": "admin",
        "role": 2,  # Admin
        "organization_name": "Admin Organization",
    },
    {
        "name": "user",
        "email": "user@gmail.com",
        "password": "user",
        "role": 1,  # Client
        "organization_name": "User Organization",
    },
]


def seed_developers(db: Session) -> None:
    """Seed developer accounts defined in DEVELOPER_SEEDS if not already present."""
    for item in DEVELOPER_SEEDS:
        existing = (
            db.query(models.Developer)
            .filter(models.Developer.email == item["email"])
            .first()
        )
        if not existing:
            db.add(
                models.Developer(
                    name=item["name"],
                    email=item["email"],
                    password=hash_password(item["password"]),
                )
            )
    db.commit()


def seed_users(db: Session) -> None:
    """Seed Admin and Client accounts defined in USER_SEEDS if not already present."""
    for item in USER_SEEDS:
        existing_user = (
            db.query(models.User)
            .filter(models.User.email == item["email"])
            .first()
        )
        if existing_user:
            continue

        org = (
            db.query(models.Organization)
            .filter(models.Organization.organization_name == item["organization_name"])
            .first()
        )
        if not org:
            org = models.Organization(organization_name=item["organization_name"])
            db.add(org)
            db.commit()
            db.refresh(org)

        db.add(
            models.User(
                name=item["name"],
                email=item["email"],
                role=item["role"],
                password=hash_password(item["password"]),
                password_code=item["password"],
                organization_id=org.id,
            )
        )
    db.commit()


def seed_all(db: Session) -> None:
    """Run all database seeds."""
    seed_developers(db)
    seed_users(db)


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_all(db)
    print("All seeds applied successfully.")
