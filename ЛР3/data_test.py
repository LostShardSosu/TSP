from BD import engine, factory_sesion
from models import Base, RoleType, StatusOrder
from CRUD_users import create_user
from CRUD_product import create_product
from CRUD_cart import add_to_cart
from CRUD_order import create_order, update_order_status

Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)
db = factory_sesion()

admin = create_user(db,"admin","1234", RoleType.ADMIN)
yaroslav  = create_user(db,"yaroslav", "yaroslav123", RoleType.USER)
ilham  = create_user(db,"ilham", "ilham123", RoleType.USER)

p1 = create_product(db, "Спиннинг Shi", 12000, 5)
p2 = create_product(db, "Катушка Da", 8500, 10)
p3 = create_product(db, "Леска B", 750, 100)

add_to_cart(db, yaroslav.id, p1.id, 1)
add_to_cart(db, yaroslav.id, p2.id, 2)
add_to_cart(db, ilham.id, p3.id, 5)

o1 = create_order(db, yaroslav.id)
o2 = create_order(db, ilham.id)
update_order_status(db, o2.id, StatusOrder.PROCESS)

print(f"admin={admin.id}, yaroslav={yaroslav.id}, ilham={ilham.id}")
print(f"order1={o1.id} ({o1.status.value}), order2={o2.id} ({o2.status.value})")
print(f"Остаток спиннинга после заказа: {p1.in_stock}")

db.close()