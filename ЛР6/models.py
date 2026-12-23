from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Numeric, Integer, ForeignKey, DateTime, Boolean
import enum
import sqlalchemy
from datetime import datetime


class StatusOrder(str, enum.Enum):
    CREATE = "create"
    PROCESS = "process"
    COMPLETE = "complete"


class RoleType(str, enum.Enum):
    ADMIN = "Admin"
    USER = "User"


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    in_stock: Mapped[int] = mapped_column(default=0, nullable=False)

    cart_items: Mapped[list["CartItem"]] = relationship(back_populates="product", cascade="all, delete-orphan")
    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="product", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(100), nullable=False)
    password: Mapped[str] = mapped_column(String(50), nullable=False)
    role: Mapped[RoleType] = mapped_column(sqlalchemy.Enum(RoleType), nullable=False, default=RoleType.USER)

    cart: Mapped["Cart"] = relationship(back_populates="user", cascade="all, delete-orphan")
    orders: Mapped[list["Order"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    loyalty: Mapped["LoyaltyAccount"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")


class Cart(Base):
    @property
    def total(self):
        return sum(item.count * item.product.price for item in self.items)

    __tablename__ = "carts"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_user: Mapped[int] = mapped_column(ForeignKey("users.id"))

    user: Mapped["User"] = relationship(back_populates="cart")
    items: Mapped[list["CartItem"]] = relationship(back_populates="cart", cascade="all, delete-orphan")


class CartItem(Base):
    __tablename__ = "cart_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_cart: Mapped[int] = mapped_column(ForeignKey("carts.id"))
    id_product: Mapped[int] = mapped_column(ForeignKey("products.id"))
    count: Mapped[int] = mapped_column(default=0, nullable=False)

    cart: Mapped["Cart"] = relationship(back_populates="items")
    product: Mapped["Product"] = relationship(back_populates="cart_items")


class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_user: Mapped[int] = mapped_column(ForeignKey("users.id"))
    date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    status: Mapped[StatusOrder] = mapped_column(sqlalchemy.Enum(StatusOrder), nullable=False)
    # Новые поля для сохранения цен и промокода в БД
    original_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    final_price: Mapped[float] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    coupon_code: Mapped[str | None] = mapped_column(String(50), nullable=True)

    user: Mapped["User"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_order: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    id_product: Mapped[int] = mapped_column(ForeignKey("products.id"))
    count: Mapped[int] = mapped_column(default=0, nullable=False)
    price_stat: Mapped[float] = mapped_column(nullable=False)

    order: Mapped["Order"] = relationship(back_populates="items")
    product: Mapped["Product"] = relationship(back_populates="order_items")


class Coupon(Base):
    __tablename__ = "coupons"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    discount: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)  
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class LoyaltyAccount(Base):
    __tablename__ = "loyalty_accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_user: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)
    balance: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_spent: Mapped[float] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    tier: Mapped[str] = mapped_column(String(20), default="BRONZE", nullable=False)

    user: Mapped["User"] = relationship(back_populates="loyalty")