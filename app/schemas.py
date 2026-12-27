from datetime import datetime, timezone
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.models import Priority, Status


def label_as_utc(value: datetime) -> datetime:
    """SQLite drops the timezone when it saves a date. Ours are always UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


UtcDatetime = Annotated[datetime, AfterValidator(label_as_utc)]

# Limited to what an integer column can hold. A larger number would otherwise
# crash the database query and return a 500.
DatabaseId = Annotated[int, Field(ge=1, le=2**31 - 1)]

# Spaces at the start and end are removed first, so a name of only spaces is
# rejected as empty.
TicketName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class TicketCreate(BaseModel):
    """What a client may send to create a ticket."""

    # Reject fields that aren't listed here, instead of silently ignoring them.
    model_config = ConfigDict(extra="forbid")

    ticket_name: TicketName
    description: str | None = None
    customer_email: EmailStr


class TicketRead(BaseModel):
    """What the API returns for a ticket."""

    # Lets FastAPI build this from a Ticket database object.
    model_config = ConfigDict(from_attributes=True)

    ticket_id: int
    ticket_name: str
    description: str | None
    status: Status
    priority: Priority
    customer_id: int
    assigned_to: int | None
    date_opened: UtcDatetime
    date_closed: UtcDatetime | None
