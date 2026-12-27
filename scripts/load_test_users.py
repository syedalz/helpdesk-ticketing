"""Load test users. Run from the project folder:

    python -m scripts.load_test_users
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine
from app.models import Role, User

TEST_USERS = [
    ("customer1@example.com", Role.CUSTOMER),
    ("customer2@example.com", Role.CUSTOMER),
    ("agent1@example.com", Role.AGENT),
    ("agent2@example.com", Role.AGENT),
]


def load_test_users() -> None:
    # Create the tables here too, so this works before the server has ever run.

    # Creates all tables
    Base.metadata.create_all(engine)

    # Open conversation with database
    with Session(engine) as session:
        existing_emails = set(session.scalars(select(User.email)))

        for email, role in TEST_USERS:
            if email not in existing_emails:
                session.add(User(email=email, role=role))
        session.commit()

        # The API has no users endpoint, so print the ids needed to create tickets.
        for user in session.scalars(select(User).order_by(User.user_id)):
            print(f"{user.user_id}  {user.role.value:<8}  {user.email}")


if __name__ == "__main__":
    load_test_users()
