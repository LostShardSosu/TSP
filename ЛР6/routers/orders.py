import os
from enum import Enum
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import grpc

from BD import get_db
from auth import get_current_user, get_current_admin
import CRUD_order
from diagrams.pydan_order import OrderResponse, OrderStatusUpdate
from diagrams.pydan_cart import CouponApply
from models import User
from rabbit_producer import publish_event
import discount_pb2
import discount_pb2_grpc

DISCOUNT_GRPC_HOST = os.getenv("DISCOUNT_GRPC_HOST", "127.0.0.1")


class StatusOrder(str, Enum):
    CREATE = "create"
    PROCESS = "process"
    COMPLETE = "complete"


router = APIRouter(prefix="/orders", tags=["Order"])


@router.post("")
def checkout_order(
    coupon_data: CouponApply | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        order = CRUD_order.create_order(db, current_user.id)
        total_price = float(order.original_price)

        if coupon_data and coupon_data.coupon_code:
            with grpc.insecure_channel(f"{DISCOUNT_GRPC_HOST}:50051") as channel:
                stub = discount_pb2_grpc.DiscountServiceStub(channel)
                grpc_req = discount_pb2.DiscountRequest(
                    user_id=current_user.id,
                    original_price=total_price,
                    coupon_code=coupon_data.coupon_code
                )
                grpc_resp = stub.ApplyCoupon(grpc_req)

            final_price = round(float(grpc_resp.price_after_sale), 2)

            if grpc_resp.is_sale_work:
                order = CRUD_order.apply_order_discount(
                    db, order, final_price, coupon_data.coupon_code
                )

            publish_event(
                event_type="order_created",
                user_id=current_user.id,
                payload={
                    "order_id": order.id,
                    "status": str(order.status.value if hasattr(order.status, "value") else order.status),
                    "final_price": final_price,
                },
            )

            return {
                "id": order.id,
                "status": order.status,
                "price_before": round(float(grpc_resp.price_before), 2),
                "sale_percent": round(float(grpc_resp.sale), 2),
                "final_order_price": final_price,
                "coupon_applied": grpc_resp.is_sale_work,
                "grpc_message": grpc_resp.text_message
            }

        publish_event(
            event_type="order_created",
            user_id=current_user.id,
            payload={
                "order_id": order.id,
                "status": str(order.status.value if hasattr(order.status, "value") else order.status),
                "final_price": total_price,
            },
        )
        return {
            "id": order.id,
            "status": order.status,
            "final_order_price": total_price,
            "coupon_applied": False
        }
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
        updated_order = CRUD_order.update_order_status(db, id_order, status_data.status)

        owner_id = getattr(updated_order, "id_user", getattr(updated_order, "user_id", None))
        if owner_id is not None:
            publish_event(
                event_type="order_status_updated",
                user_id=owner_id,
                payload={
                    "order_id": updated_order.id,
                    "new_status": str(status_data.status.value if hasattr(status_data.status, "value") else status_data.status),
                },
            )

        return updated_order
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/statuses", response_model=list[str])
def get_statuses():
    return [s.value for s in StatusOrder]