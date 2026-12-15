from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin
from app.exceptions import DomainError
from app.models import Product
from app.repositories.category import CategoryRepository
from app.repositories.product import ProductRepository
from app.routers._errors import to_http
from app.schemas import ProductCreate, ProductOut, ProductUpdate
from app.services.product import ProductService

router = APIRouter(prefix="/products", tags=["products"])


def get_product_service(db: Annotated[Session, Depends(get_db)]) -> ProductService:
    return ProductService(ProductRepository(db), CategoryRepository(db))


@router.get("", response_model=list[ProductOut])
def list_products(
    service: Annotated[ProductService, Depends(get_product_service)],
    category_id: int | None = Query(default=None),
    search: str | None = Query(default=None),
) -> list[Product]:
    return service.list(category_id=category_id, search=search)


@router.get("/{product_id}", response_model=ProductOut)
def get_product(
    product_id: int,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> Product:
    try:
        return service.get(product_id)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.post(
    "",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_admin)],
)
def create_product(
    payload: ProductCreate,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> Product:
    try:
        return service.create(payload)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.patch(
    "/{product_id}",
    response_model=ProductOut,
    dependencies=[Depends(get_current_admin)],
)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> Product:
    try:
        return service.update(product_id, payload)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_current_admin)],
)
def delete_product(
    product_id: int,
    service: Annotated[ProductService, Depends(get_product_service)],
) -> None:
    try:
        service.delete(product_id)
    except DomainError as exc:
        raise to_http(exc) from exc
