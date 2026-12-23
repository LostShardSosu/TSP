from pydantic import BaseModel, ConfigDict
from diagrams.pydan_product import ProductResponse
from datetime import datetime
from models import StatusOrder


class OrderItemResponse(BaseModel):
    id: int
    id_product: int
    count: int
    price_stat: float
    product: ProductResponse

    model_config = ConfigDict(from_attributes=True)


class OrderResponse(BaseModel):
    id: int
    id_user: int
    date: datetime
    status: StatusOrder
    items: list[OrderItemResponse]

    model_config = ConfigDict(from_attributes=True)


class OrderStatusUpdate(BaseModel):
    status: StatusOrder
