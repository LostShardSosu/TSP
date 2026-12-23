from fastapi import FastAPI, APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from BD import get_db
from auth import get_current_admin
import CRUD_product
from diagrams.pydan_product import ProductResponse, ProductCreate
from models import User


router = APIRouter(prefix="/products", tags=["Product"])


@router.get("", response_model=list[ProductResponse])
def read_products(db: Session = Depends(get_db)):
    return CRUD_product.get_all_products(db)


@router.get("/{id_product}", response_model=ProductResponse)
def read_one_product(id_product: int, db: Session = Depends(get_db)):

    product = CRUD_product.get_product_id(db, id_product)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("", response_model=ProductResponse)
def create_product_endpoint(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    try:
        return CRUD_product.create_product(
            db=db,
            name=product_data.name,
            price=product_data.price,
            in_stock=product_data.in_stock
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{id_product}/stock", response_model=ProductResponse)
def update_stock_endpoint(
    id_product: int,
    delta: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    try:
        return CRUD_product.update_product_stock(db, id_product, delta)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{id_product}")
def delete_product_endpoint(
    id_product: int, 
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    if not CRUD_product.delete_product(db, id_product):
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": f"Product {id_product} deleted"}



@router.put("/{id_product}", response_model=ProductResponse)
def edit_product_endpoint(
    id_product: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    try:
        return CRUD_product.edit_product(db, id_product, **product_data.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
