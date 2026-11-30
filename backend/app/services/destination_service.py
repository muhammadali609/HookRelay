"""Business logic for destination management."""

import secrets

from sqlalchemy.orm import Session

from backend.app.models.destination import Destination
from backend.app.schemas.destination import DestinationCreate, DestinationUpdate
from backend.app.utils.ssrf import is_safe_destination_url


class DestinationValidationError(Exception):
    pass


def create_destination(db: Session, data: DestinationCreate) -> Destination:
    safe, reason = is_safe_destination_url(data.url)
    if not safe:
        raise DestinationValidationError(reason)

    # Auto-generate a signing secret if one was not provided
    signing_secret = data.signing_secret or secrets.token_hex(32)

    dest = Destination(
        name=data.name,
        url=data.url,
        description=data.description,
        signing_secret=signing_secret,
        is_active=True,
    )
    db.add(dest)
    db.commit()
    db.refresh(dest)
    return dest


def list_destinations(db: Session, active_only: bool = False) -> list[Destination]:
    query = db.query(Destination)
    if active_only:
        query = query.filter(Destination.is_active == True)
    return query.order_by(Destination.id.asc()).all()


def get_destination(db: Session, destination_id: int) -> Destination | None:
    return db.query(Destination).filter(Destination.id == destination_id).first()


def update_destination(
    db: Session, destination: Destination, data: DestinationUpdate
) -> Destination:
    if data.url is not None:
        safe, reason = is_safe_destination_url(data.url)
        if not safe:
            raise DestinationValidationError(reason)
        destination.url = data.url

    if data.name is not None:
        destination.name = data.name
    if data.description is not None:
        destination.description = data.description
    if data.signing_secret is not None:
        destination.signing_secret = data.signing_secret
    if data.is_active is not None:
        destination.is_active = data.is_active

    db.commit()
    db.refresh(destination)
    return destination


def delete_destination(db: Session, destination: Destination) -> None:
    db.delete(destination)
    db.commit()
