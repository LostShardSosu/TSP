from sqlalchemy.orm import Session
from models import Product
from tools import return_eror


def create_product(db: Session, name: str, price: float, in_stock: int) -> Product:
    new_product = Product(name=name, price = price, in_stock = in_stock)
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product



def get_product_id(db: Session, id_product: int) -> Product | None:
    return db.get(Product,id_product)

def get_all_products(db:Session) -> list[Product]:
    return db.query(Product).all()

def get_product_name(db: Session, name) -> Product | None:
    return db.query(Product).filter(Product.name==name).first()



def update_product_stock(db: Session, id_product: int, delta_stock: int) -> Product:
    update_product = db.get(Product, id_product)
    if not update_product:
        return_eror("Product not found")
    
    new_stock = update_product.in_stock + delta_stock
    if new_stock < 0:
        return_eror("Error stock product")
    else:
        update_product.in_stock = new_stock
        db.commit()
        return update_product

def update_product_price(db: Session, id_product: int, new_price: float ) -> Product:
    update_product = db.get(Product, id_product)
    if not update_product:
        return_eror("Product not found")

    if new_price < 0:
        return_eror("Price is Negative")
    else:
        update_product.price = new_price
        db.commit()
        return update_product

def update_product_name(db: Session, id_product: int, new_name: str) -> Product:
    update_product = db.get(Product, id_product)
    if not update_product:
        return_eror("Product not found")

    update_product.name = new_name
    db.commit()
    return update_product



def delete_product(db: Session, id_product: int) -> bool:
    del_product = db.get(Product, id_product)
    if not del_product:
        return False
    db.delete(del_product)
    db.commit()
    return True
    




def edit_product(db: Session, id_product: int, name: str, price: float, in_stock: int):
    product = get_product_id(db, id_product)
    if not product:
        return_eror("Product not found")
    product.name = name
    product.price = price
    product.in_stock = in_stock
    db.commit()
    return product
