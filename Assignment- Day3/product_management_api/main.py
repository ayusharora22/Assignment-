from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import models  # noqa: F401  (registers the tables)
from config.database import Base, create_database_if_missing, engine, get_db
from config.logger import get_logger
from config.settings import settings
from schemas.category_schema import (
    CategoryCreate,
    CategoryDetail,
    CategoryResponse,
    CategoryUpdate,
)
from schemas.product_schema import (
    ProductCreate,
    ProductDetail,
    ProductResponse,
    ProductUpdate,
)
from services import category_service, product_service

log = get_logger("main")

create_database_if_missing()
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)


@app.exception_handler(IntegrityError)
async def handle_integrity_error(request: Request, exc: IntegrityError):
    log.warning("Integrity error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=409, content={"detail": "Request conflicts with existing data"})


@app.exception_handler(SQLAlchemyError)
async def handle_database_error(request: Request, exc: SQLAlchemyError):
    log.error("Database error on %s %s: %s", request.method, request.url.path, exc.__class__.__name__)
    return JSONResponse(status_code=500, content={"detail": "Internal database error"})


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception):
    log.error("Unexpected error on %s %s: %s", request.method, request.url.path, exc.__class__.__name__)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# ---------------------------------------------------------------- categories


@app.post("/categories", response_model=CategoryResponse, status_code=201, tags=["Categories"])
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    return category_service.create_category(db, data)


@app.get("/categories", response_model=list[CategoryResponse], tags=["Categories"])
def list_categories(db: Session = Depends(get_db)):
    return category_service.list_categories(db)


@app.get("/categories/{category_id}", response_model=CategoryDetail, tags=["Categories"])
def get_category(category_id: int, db: Session = Depends(get_db)):
    return category_service.find_category(db, category_id)


@app.put("/categories/{category_id}", response_model=CategoryResponse, tags=["Categories"])
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
    return category_service.update_category(db, category_id, data)


@app.delete("/categories/{category_id}", tags=["Categories"])
def delete_category(category_id: int, db: Session = Depends(get_db)):
    return category_service.delete_category(db, category_id)


# ---------------------------------------------------------------- products


@app.post("/products", response_model=ProductResponse, status_code=201, tags=["Products"])
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    return product_service.create_product(db, data)


@app.get("/products", response_model=list[ProductResponse], tags=["Products"])
def list_products(db: Session = Depends(get_db)):
    return product_service.list_products(db)


@app.get("/products/{product_id}", response_model=ProductDetail, tags=["Products"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    return product_service.find_product(db, product_id)


@app.put("/products/{product_id}", response_model=ProductResponse, tags=["Products"])
def update_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    return product_service.update_product(db, product_id, data)


@app.delete("/products/{product_id}", tags=["Products"])
def delete_product(product_id: int, db: Session = Depends(get_db)):
    return product_service.delete_product(db, product_id)
