from pydantic import BaseModel, ConfigDict, Field

class ProductBase(BaseModel):
    name: str
    price: float = Field(gt=0)
    in_stock: int = Field(ge=0)

class ProductCreate(ProductBase):
    name: str = Field(min_length=1, max_length=100, pattern=r"\S")
    price: float = Field(ge=0.01, le=99999999.99)

class ProductResponse(ProductBase):
    id: int

    model_config = ConfigDict(from_attributes=True)