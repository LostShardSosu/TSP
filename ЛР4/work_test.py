from BD import factory_sesion
from models import RoleType, StatusOrder
from CRUD_users import create_user, get_user_id, update_user_password, delete_user
from CRUD_product import (create_product, get_all_products, update_product_price,update_product_stock, delete_product)
from CRUD_cart import create_or_get_cart, add_to_cart, delete_cart
from CRUD_order import create_order, update_order_status

db = factory_sesion()

u = create_user(db, "user_test", "1234", RoleType.USER)
rod = create_product(db, "Спиннинг", 9000, 3)
reel = create_product(db, "Катушка", 4000, 5)
print(f"Создан user id={u.id}, товаров={len(get_all_products(db))}")

print(f"get_user_id -> {get_user_id(db, u.id).login}")

update_user_password(db, u.id, "newpass") 
print(f"пароль -> {u.password}")

update_product_price(db, rod.id, 9500)
print(f"цена -> {rod.price}")

update_product_stock(db, rod.id, +2)
print(f"остаток -> {rod.in_stock}")

try:
    create_user(db, "user_test", "x", RoleType.USER)
except ValueError as e:
    print(f"дубликат логина: {e}")

try:
    update_product_price(db, rod.id, -1)
except ValueError as e:
    print(f"отриц. цена: {e}")

try:
    update_product_stock(db, rod.id, -1000)
except ValueError as e:
    print(f"отриц. остаток: {e}")

add_to_cart(db, u.id, rod.id, 2)
add_to_cart(db, u.id, reel.id, 1)
add_to_cart(db, u.id, rod.id, 1)  
cart = create_or_get_cart(db, u.id)
print(f"корзина: {[(i.product.name, i.count) for i in cart.items]}")

try:
    add_to_cart(db, u.id, reel.id, 0)
except ValueError as e:
    print(f"нулевое кол-во: {e}")

try:
    add_to_cart(db, u.id, rod.id, 999)
except ValueError as e:
    print(f"превышение остатка: {e}")

order = create_order(db, u.id)
print(f"Заказ id={order.id}, status={order.status.value}, позиций={len(order.items)}")
print(f"остаток спиннинга после заказа: {rod.in_stock}")

update_order_status(db, order.id, StatusOrder.COMPLETE)
print(f"статус заказа -> {order.status.value}")

empty = create_user(db, "empty", "p", RoleType.USER)
try:
    create_order(db, empty.id)
except ValueError as e:
    print(f"пустая корзина: {e}")

delete_cart(db, cart.id); print(f"корзина {cart.id} удалена")
tmp = create_product(db, "Времянка", 100.0, 1)
print(f"удаление товара: {delete_product(db, tmp.id)}")
create_or_get_cart(db, empty.id)
print(f"удаление юзера: {delete_user(db, empty.id)}")

db.close()