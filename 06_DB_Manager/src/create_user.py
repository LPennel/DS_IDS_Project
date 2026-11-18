## Owner: Lawson Pennel (DB Manager) - drafted by Saif for JWT login, Lawson to review
## Creates (or resets the password of) a dashboard login user in USERS.
## The password is stored ONLY as a bcrypt hash. It is never printed or saved in plain text.
##
## Run from 06_DB_Manager (DB_PASSWORD must be set in this window):
##   .\.venv\Scripts\python.exe src\create_user.py

import getpass
import sys
from datetime import datetime

import bcrypt
from sqlalchemy.orm import sessionmaker

from SQLAlchemy_IDS_ConnectMySQL import engine
from SQLAlchemy_IDS_CreateTables import Users


MIN_PASSWORD_LENGTH = 8

Session = sessionmaker(bind=engine)


def next_user_id(session):
    # U-001, U-002, ... (fits USERS.user_id VARCHAR(10))
    existing = [
        row.user_id for row in session.query(Users.user_id).all()
        if row.user_id and row.user_id.startswith("U-")
    ]
    numbers = [int(uid[2:]) for uid in existing if uid[2:].isdigit()]
    return f"U-{(max(numbers) + 1) if numbers else 1:03d}"


def ask_password():
    password = getpass.getpass("Password (input hidden): ")
    confirm = getpass.getpass("Repeat password: ")

    if password != confirm:
        sys.exit("Passwords do not match. Nothing was saved.")
    if len(password) < MIN_PASSWORD_LENGTH:
        sys.exit(f"Password must be at least {MIN_PASSWORD_LENGTH} characters. Nothing was saved.")

    return password


def main():
    username = input("Username: ").strip()
    if not username:
        sys.exit("Username cannot be empty. Nothing was saved.")

    session = Session()

    try:
        existing = (
            session.query(Users)
            .filter(Users.user_name == username)
            .first()
        )

        if existing:
            answer = input(
                f"User '{username}' already exists ({existing.user_id}). "
                "Reset the password? (y/n): "
            ).strip().lower()
            if answer != "y":
                sys.exit("Nothing was changed.")

        password = ask_password()

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        if existing:
            existing.password_hash = password_hash
            action = "PASSWORD RESET"
            user_id = existing.user_id
        else:
            user_id = next_user_id(session)
            session.add(Users(
                user_id=user_id,
                user_name=username,
                password_hash=password_hash,
                created_at=datetime.now()
            ))
            action = "CREATED"

        session.commit()

        print()
        print(f"USER {action}")
        print("------------")
        print(f"User ID:  {user_id}")
        print(f"Username: {username}")
        print(f"Stored:   bcrypt hash ({password_hash[:7]}..., {len(password_hash)} chars)")

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


if __name__ == "__main__":
    main()
