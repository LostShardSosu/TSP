import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import grpc

from BD import get_db
from auth import get_current_user
import CRUD_cart
from diagrams.pydan_cart import CartItemCreate, CartItemsResponse, CartResponse, CouponApply
from models import User
import discount_pb2
import discount_pb2_grpc

DISCOUNT_GRPC_HOST = os.getenv("DISCOUNT_GRPC_HOST", "127.0.0.1")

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


@router.post("/coupon")
def ApplyCouponTask(
    coupon_data: CouponApply,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart = CRUD_cart.create_or_get_cart(db, current_user.id)
    total = float(sum(item.product.price * item.count for item in cart.items))

    with grpc.insecure_channel(f"{DISCOUNT_GRPC_HOST}:50051") as channel:
        stub = discount_pb2_grpc.DiscountServiceStub(channel)
        send_request = discount_pb2.DiscountRequest(
            user_id=current_user.id,
            original_price=total,
            coupon_code=coupon_data.coupon_code
        )
        response: discount_pb2.DiscountResponse = stub.ApplyCoupon(send_request)
        return {
            "price_before": round(response.price_before, 2),
            "sale": round(response.sale, 2),
            "price_after_sale": round(response.price_after_sale, 2),
            "is_sale_work": response.is_sale_work,
            "text_message": response.text_message
        }
