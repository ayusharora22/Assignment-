from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.product_model import Product
from models.category_model import Category
from schemas.product_schema import ProductCreate, ProductUpdate

log = get_logger("product_service")

STATUSES = ("Active", "Inactive")


def check_category(db: Session, category_id: int) -> None:
    owner = db.get(Category, category_id)
    if owner is None:
        log.warning("Category %s not found", category_id)
        raise HTTPException(status_code=404, detail="Category not found")
    if owner.status != "Active":
        log.warning("Category %s is inactive", category_id)
        raise HTTPException(status_code=400, detail="Cannot assign a product to an inactive category")


def find_product(db: Session, product_id: int) -> Product:
    row = db.get(Product, product_id)
    if row is None:
        log.warning("Product %s not found", product_id)
        raise HTTPException(status_code=404, detail="Product not found")
    return row


def create_product(db: Session, data: ProductCreate) -> Product:
    check_category(db, data.category_id)
    row = Product(**data.model_dump())
    db.add(row)
    commit_session(db, "creating product")
    db.refresh(row)
    log.info("Created product %s", row.product_id)
    return row


def list_products(db: Session):
    return db.scalars(select(Product).order_by(Product.product_id)).all()


def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
    row = find_product(db, product_id)
    if data.category_id != row.category_id:
        check_category(db, data.category_id)
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating product")
    db.refresh(row)
    log.info("Updated product %s", product_id)
    return row


def delete_product(db: Session, product_id: int) -> dict:
    row = find_product(db, product_id)
    db.delete(row)
    commit_session(db, "deleting product")
    log.info("Deleted product %s", product_id)
    return {"message": "Product deleted successfully"}
