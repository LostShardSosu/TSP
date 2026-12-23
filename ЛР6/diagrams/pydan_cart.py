from pydantic import BaseModel,ConfigDict, Field
from diagrams.pydan_product import ProductResponse

class CartItemCreate(BaseModel):
    id_product: int
    count: int = Field(gt=0)

class CartItemsResponse(BaseModel):
    id: int
    id_product: int
    count: int
    product: ProductResponse

    model_config = ConfigDict(from_attributes=True)

class CartResponse(BaseModel):
    total: float
    id: int
    id_user: int
    items: list[CartItemsResponse]

    model_config = ConfigDict(from_attributes=True)

class CouponApply(BaseModel):
    coupon_code: str
    