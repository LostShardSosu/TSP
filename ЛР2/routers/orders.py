from enum import Enum
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from BD import get_db
from auth import get_current_user, get_current_admin
import CRUD_order
from diagrams.pydan_order import OrderResponse, OrderStatusUpdate
from models import User


class StatusOrder(str, Enum):
    CREATE = "create"
    PROCESS = "process"
    COMPLETE = "complete"


router = APIRouter(prefix="/orders", tags=["Order"])


@router.post("", response_model=OrderResponse)
def checkout_order(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return CRUD_order.create_order(db, current_user.id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[OrderResponse])
def get_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return current_user.orders


@router.patch("/{id_order}/status", response_model=OrderResponse)
def change_order_status(
    id_order: int,
    status_data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    try:
        return CRUD_order.update_order_status(db, id_order, status_data.status)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/statuses", response_model=list[str])
def get_statuses():
    return [s.value for s in StatusOrder]
