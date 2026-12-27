from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import Role, Ticket, User
from app.schemas import DatabaseId, TicketCreate, TicketRead

router = APIRouter(prefix="/tickets", tags=["tickets"])

SessionDep = Annotated[Session, Depends(get_session)]


def find_user_by_email(session: Session, email: str) -> User | None:
    """Find a user by email, ignoring upper/lower case."""
    return session.scalar(select(User).where(func.lower(User.email) == email.lower()))


def get_or_create_user(session: Session, email: str) -> User:
    """Return the user with this email, adding a new customer if there isn't one.

    This does not commit. The caller commits the user and ticket together.
    """
    user = find_user_by_email(session, email)
    if user is not None:
        return user

    # Saved in lowercase so the unique rule also catches "A@x.com" and "a@x.com".
    user = User(email=email.lower(), role=Role.CUSTOMER)
    session.add(user)
    try:
        # Sends the insert now, so the database sets user_id, but doesn't commit.
        session.flush()
    except IntegrityError:
        # Another request added the same email after we looked. Use that user.
        session.rollback()
        user = find_user_by_email(session, email)
        if user is None:
            raise
    return user


@router.post("", response_model=TicketRead, status_code=201)
def create_ticket(data: TicketCreate, session: SessionDep):
    # This can be an agent, because agents can report tickets too.
    reporter = get_or_create_user(session, data.customer_email)

    # Status, priority and date_opened come from the defaults in models.py.
    ticket = Ticket(
        ticket_name=data.ticket_name,
        description=data.description,
        customer_id=reporter.user_id,
    )
    session.add(ticket)
    # Saves the ticket and any new user together. If either fails, neither is saved.
    session.commit()
    return ticket


@router.get("", response_model=list[TicketRead])
def list_tickets(session: SessionDep):
    return session.scalars(select(Ticket).order_by(Ticket.ticket_id)).all()


@router.get("/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: DatabaseId, session: SessionDep):
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found")
    return ticket
