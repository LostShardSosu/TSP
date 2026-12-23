from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from BD import get_db
from auth import get_current_user
import CRUD_cart
from diagrams.pydan_cart import CartItemCreate, CartItemsResponse, CartResponse
from models import User

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.get("", response_model=CartResponse)
def get_my_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return CRUD_cart.create_or_get_cart(db, current_user.id)


@router.post("/items", response_model=CartItemsResponse)
def add_item_to_my_cart(
    item_data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return CRUD_cart.add_to_cart(
            db=db,
            id_user=current_user.id,
            id_product=item_data.id_product,
            count=item_data.count
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
