from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.schemas.destination import (
    DestinationCreate,
    DestinationResponse,
    DestinationUpdate,
)
from backend.app.services.destination_service import (
    DestinationValidationError,
    create_destination,
    delete_destination,
    get_destination,
    list_destinations,
    update_destination,
)

router = APIRouter(prefix="/destinations", tags=["Destinations"])


@router.post("", response_model=DestinationResponse, status_code=status.HTTP_201_CREATED)
def create(
    data: DestinationCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    try:
        dest = create_destination(db, data)
    except DestinationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    return DestinationResponse.model_validate(dest)


@router.get("", response_model=list[DestinationResponse])
def list_all(
    active_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return [DestinationResponse.model_validate(d) for d in list_destinations(db, active_only)]


@router.get("/{destination_id}", response_model=DestinationResponse)
def get_one(
    destination_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    dest = get_destination(db, destination_id)
    if not dest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Destination {destination_id} not found")
    return DestinationResponse.model_validate(dest)


@router.patch("/{destination_id}", response_model=DestinationResponse)
def update_one(
    destination_id: int,
    data: DestinationUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    dest = get_destination(db, destination_id)
    if not dest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Destination {destination_id} not found")
    try:
        updated = update_destination(db, dest, data)
    except DestinationValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    return DestinationResponse.model_validate(updated)


@router.delete("/{destination_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_one(
    destination_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    dest = get_destination(db, destination_id)
    if not dest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Destination {destination_id} not found")
    delete_destination(db, dest)
