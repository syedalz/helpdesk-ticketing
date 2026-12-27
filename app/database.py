from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session

DATABASE_URL = "sqlite:///helpdesk.db"

engine = create_engine(DATABASE_URL)


# SQLite ignores foreign keys unless this is turned on for each connection.
# Remove this when moving to PostgreSQL, which always enforces them.
@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys=ON")


class Base(DeclarativeBase):
    pass


def get_session():
    """Give each request its own session, and close it when the request ends."""
    with Session(engine) as session:
        yield session
