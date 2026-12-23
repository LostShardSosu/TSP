from sqlalchemy.orm import Session
from tools import return_eror
from models import Cart, CartItem, Product, User

def create_or_get_cart(db: Session, id_user: int) -> Cart:
    old_new_cart = db.query(Cart).filter(Cart.id_user == id_user).first()
    if old_new_cart:
        return old_new_cart
    else:
        old_new_cart = Cart(id_user=id_user)
        db.add(old_new_cart)
        db.commit()
        db.refresh(old_new_cart)
        return old_new_cart


def add_to_cart(db: Session, id_user:int, id_product: int, count:int) -> CartItem:

    if count <=0:
        return_eror("Amount must be > 0")

    product = db.get(Product, id_product)
    if not product:
        return_eror("Product not found")

    cart_user = create_or_get_cart(db, id_user)
    found_item = None
    for item in cart_user.items:
        if item.id_product == id_product:
            found_item = item
            break

    if found_item:
        if found_item.count + count > product.in_stock:
            return_eror("Overall limit product")
        else:
            found_item.count += count
            db.commit()
            return found_item
    else:
        if count > product.in_stock:
            return_eror("Overall limit product")
        else:
            found_item = CartItem( id_cart = cart_user.id,  id_product=id_product,count = count)
            db.add(found_item)
            db.commit()
            db.refresh(found_item)
            return found_item
        


def delete_cart(db: Session,id_cart) -> bool:
    del_cart = db.get(Cart,id_cart)
    if not del_cart:
        return False

    db.delete(del_cart)
    db.commit()
    return True


def remove_item(db: Session, id_user: int, item_id: int):
    cart = create_or_get_cart(db, id_user)
    item = db.query(CartItem).filter_by(id_cart=cart.id, id=item_id).first()
    if not item:
        return_eror("Позиция не найдена в корзине")
    db.delete(item)
    db.commit()
