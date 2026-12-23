from sqlalchemy.orm import Session
from tools import return_eror
from models import Order, OrderItem, StatusOrder
from CRUD_cart import create_or_get_cart
from datetime import datetime


def create_order(db: Session, id_user: int) -> Order:
    user_cart = create_or_get_cart(db, id_user)
    if not user_cart.items:
        return_eror("Your Cart is Empty")

    for item in user_cart.items:
        if item.count > item.product.in_stock:
            return_eror("Product not on the storage in this Amount")

    new_order = Order(
        id_user=id_user,
        date=datetime.utcnow(),
        status=StatusOrder.CREATE,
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


def update_order_status(db: Session, id_order: int, new_status: StatusOrder) -> Order:
    update_order = db.get(Order, id_order)
    if not update_order:
        return_eror("Order not found")

    update_order.status = new_status
    db.commit()
    db.refresh(update_order)
    return update_order
