"""Данные для локальной демонстрации без очистки таблиц."""
from BD import engine, SessionLocal
from models import Base, RoleType
import CRUD_product
import CRUD_users

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if not CRUD_users.get_user_login(db, "shopadmin"):
            CRUD_users.create_user(db, "shopadmin", "fishing6", RoleType.ADMIN)
        for name, price, stock in [
            ("Спиннинг Shimano Catana", 12000, 5),
            ("Катушка Daiwa Ninja", 8500, 10),
            ("Леска Balsax 0,25 мм", 750, 100),
        ]:
            if not CRUD_product.get_product_name(db, name):
                CRUD_product.create_product(db, name, price, stock)
    print("Данные для демонстрации добавлены.")
