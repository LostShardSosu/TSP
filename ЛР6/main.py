from pathlib import Path
from fastapi.staticfiles import StaticFiles
from httpx import HTTPStatusError
from fastapi import FastAPI, APIRouter

from BD import engine
from models import Base
from routers import products, cart, orders, users, loyalty, web


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Fishing Shop API")

api_router = APIRouter(prefix="/api")

api_router.include_router(users.router)
api_router.include_router(products.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(loyalty.router)

app.include_router(api_router)

app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.include_router(web.router)

app.add_exception_handler(HTTPStatusError, web.api_error)
