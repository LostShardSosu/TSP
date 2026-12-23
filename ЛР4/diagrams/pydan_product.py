from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str
    price: float = Field(gt=0)
    in_stock: int = Field(ge=0)


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
