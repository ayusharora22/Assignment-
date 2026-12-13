from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import commit_session
from config.logger import get_logger
from models.product_model import Product
from models.category_model import Category
from schemas.category_schema import CategoryCreate, CategoryUpdate

log = get_logger("category_service")


def name_in_use(db: Session, value: str, ignore_id: int | None = None) -> bool:
    query = select(Category.category_id).where(func.lower(Category.category_name) == value.lower())
    if ignore_id is not None:
        query = query.where(Category.category_id != ignore_id)
    return db.scalar(query) is not None


def find_category(db: Session, category_id: int) -> Category:
    row = db.get(Category, category_id)
    if row is None:
        log.warning("Category %s not found", category_id)
        raise HTTPException(status_code=404, detail="Category not found")
    return row


def create_category(db: Session, data: CategoryCreate) -> Category:
    if name_in_use(db, data.category_name):
        raise HTTPException(status_code=409, detail="Category with this category name already exists")
    row = Category(**data.model_dump())
    db.add(row)
    commit_session(db, "creating category")
    db.refresh(row)
    log.info("Created category %s", row.category_id)
    return row


def list_categories(db: Session):
    return db.scalars(select(Category).order_by(Category.category_id)).all()


def update_category(db: Session, category_id: int, data: CategoryUpdate) -> Category:
    row = find_category(db, category_id)
    if name_in_use(db, data.category_name, ignore_id=category_id):
        raise HTTPException(status_code=409, detail="Category with this category name already exists")
    for field, value in data.model_dump().items():
        setattr(row, field, value)
    commit_session(db, "updating category")
    db.refresh(row)
    log.info("Updated category %s", category_id)
    return row


def delete_category(db: Session, category_id: int) -> dict:
    row = find_category(db, category_id)
    linked = db.scalar(select(func.count()).select_from(Product).where(Product.category_id == category_id))
    if linked:
        log.warning("Refused to delete category %s: %s linked products", category_id, linked)
        raise HTTPException(status_code=409, detail="Cannot delete a category that still has products")
    db.delete(row)
    commit_session(db, "deleting category")
    log.info("Deleted category %s", category_id)
    return {"message": "Category deleted successfully"}
