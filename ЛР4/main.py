from fastapi import FastAPI, APIRouter

from BD import engine
from models import Base
from routers import products, cart, orders, users, loyalty


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fishing Shop API")

api_router = APIRouter(prefix="/api")

api_router.include_router(users.router)
api_router.include_router(products.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(loyalty.router)

app.include_router(api_router)
