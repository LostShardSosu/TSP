from sqlalchemy.orm import Session
from tools import return_eror
from models import Order, OrderItem, StatusOrder
from CRUD_cart import create_or_get_cart
from datetime import datetime


def create_order(db: Session, id_user: int) -> Order:
    user_cart = create_or_get_cart(db, id_user)
    if not user_cart.items:
        return_eror("Your Cart is Empty")

    total_price = 0.0
    for item in user_cart.items:
        if item.count > item.product.in_stock:
            return_eror("Product not on the storage in this Amount")
        total_price += float(item.product.price) * item.count

    new_order = Order(
        id_user=id_user,
        date=datetime.utcnow(),
        status=StatusOrder.CREATE,
        original_price=round(total_price, 2),
        final_price=round(total_price, 2),
        coupon_code=None,
    )
    db.add(new_order)
    db.flush()

    for item in user_cart.items:
        product = item.product
        product.in_stock -= item.count
        new_order_item = OrderItem(
            id_order=new_order.id,
            id_product=product.id,
            count=item.count,
            price_stat=float(product.price),
        )
        db.add(new_order_item)
        db.delete(item)

    db.commit()
    db.refresh(new_order)
    return new_order


def apply_order_discount(
    db: Session, order: Order, final_price: float, coupon_code: str | None = None
) -> Order:
    order.final_price = round(final_price, 2)
    order.coupon_code = coupon_code
    db.commit()
    db.refresh(order)
    return order


def update_order_status(db: Session, id_order: int, new_status: StatusOrder) -> Order:
    update_order = db.get(Order, id_order)
    if not update_order:
        return_eror("Order not found")

    update_order.status = new_status
    db.commit()
    db.refresh(update_order)
    return update_order