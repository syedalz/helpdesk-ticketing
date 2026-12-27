import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Role(str, enum.Enum):
    CUSTOMER = "customer"
    AGENT = "agent"


class Status(str, enum.Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    WAITING_ON_CUSTOMER = "Waiting on Customer"
    CLOSED = "Closed"


class Priority(str, enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


def enum_column(enum_class):
    """Store the enum's value ("In Progress") instead of its Python name
    (IN_PROGRESS), and have the database reject any other value."""
    return Enum(
        enum_class,
        values_callable=lambda members: [member.value for member in members],
        create_constraint=True,
        name=enum_class.__name__.lower(),
    )


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    role: Mapped[Role] = mapped_column(enum_column(Role))


class Ticket(Base):
    __tablename__ = "tickets"

    ticket_id: Mapped[int] = mapped_column(primary_key=True)
    ticket_name: Mapped[str]
    description: Mapped[str | None]
    status: Mapped[Status] = mapped_column(enum_column(Status), default=Status.OPEN)
    priority: Mapped[Priority] = mapped_column(
        enum_column(Priority), default=Priority.MEDIUM
    )
    customer_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    assigned_to: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))
    date_opened: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    date_closed: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
