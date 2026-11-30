from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.schemas.delivery import DeliveryDetailResponse, DeliveryListResponse, DeliveryResponse
from backend.app.services.delivery_service import get_delivery, list_deliveries

router = APIRouter(prefix="/deliveries", tags=["Deliveries"])


@router.get("", response_model=DeliveryListResponse)
def list_all(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    event_id: int | None = Query(default=None),
    destination_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items, total = list_deliveries(
        db, skip=skip, limit=limit, event_id=event_id,
        destination_id=destination_id, status=status,
    )
    return DeliveryListResponse(
        items=[DeliveryResponse.model_validate(d) for d in items],
        total=total,
        skip=skip,
        limit=limit,
    )


@router.get("/{delivery_id}", response_model=DeliveryDetailResponse)
def get_one(
    delivery_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    delivery = get_delivery(db, delivery_id)
    if not delivery:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Delivery {delivery_id} not found",
        )
    return DeliveryDetailResponse.model_validate(delivery)
