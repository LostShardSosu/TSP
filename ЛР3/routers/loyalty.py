import os
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import grpc

from BD import get_db
from auth import get_current_user
from models import User
import CRUD_cart
import loyalty_pb2
import loyalty_pb2_grpc

LOYALTY_GRPC_HOST = os.getenv("LOYALTY_GRPC_HOST", "127.0.0.1")

router = APIRouter(prefix="/cart", tags=["Loyalty"])


@router.post("/earn-points")
def earn_loyalty_points(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart = CRUD_cart.create_or_get_cart(db, current_user.id)
    order_amount = float(sum(item.product.price * item.count for item in cart.items))

    with grpc.insecure_channel(f"{LOYALTY_GRPC_HOST}:50052") as channel:
        stub = loyalty_pb2_grpc.LoyaltyServiceStub(channel)
        response = stub.CalculateEarnedPoints(
            loyalty_pb2.EarnPointsRequest(
                user_id=current_user.id,
                order_amount=order_amount
            )
        )

    return {
        "order_amount": round(order_amount, 2),
        "earned_points": response.earned_points,
        "tier": loyalty_pb2.LoyaltyTier.Name(response.tier),
        "message": response.text_message
    }


@router.post("/redeem-points")
def redeem_loyalty_points(
    points_to_redeem: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cart = CRUD_cart.create_or_get_cart(db, current_user.id)
    order_amount = float(sum(item.product.price * item.count for item in cart.items))

    with grpc.insecure_channel(f"{LOYALTY_GRPC_HOST}:50052") as channel:
        stub = loyalty_pb2_grpc.LoyaltyServiceStub(channel)
        response = stub.RedeemPoints(
            loyalty_pb2.RedeemPointsRequest(
                user_id=current_user.id,
                order_amount=order_amount,
                points_to_redeem=points_to_redeem
            )
        )

    return {
        "price_before": round(response.price_before, 2),
        "redeemed_points": response.redeemed_points,
        "remaining_points": response.remaining_points,
        "final_price": round(response.final_price, 2),
        "is_redeemed": response.is_redeemed,
        "message": response.text_message
    }