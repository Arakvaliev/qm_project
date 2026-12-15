from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin
from app.exceptions import DomainError
from app.models import Category
from app.repositories.category import CategoryRepository
from app.routers._errors import to_http
from app.schemas import CategoryCreate, CategoryOut
from app.services.category import CategoryService

router = APIRouter(prefix="/categories", tags=["categories"])


def get_category_service(db: Annotated[Session, Depends(get_db)]) -> CategoryService:
    return CategoryService(CategoryRepository(db))


@router.get("", response_model=list[CategoryOut])
def list_categories(
    service: Annotated[CategoryService, Depends(get_category_service)],
) -> list[Category]:
    return service.list()


@router.post(
    "",
    response_model=CategoryOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_current_admin)],
)
def create_category(
    payload: CategoryCreate,
    service: Annotated[CategoryService, Depends(get_category_service)],
) -> Category:
    try:
        return service.create(payload)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(get_current_admin)],
)
def delete_category(
    category_id: int,
    service: Annotated[CategoryService, Depends(get_category_service)],
) -> None:
    try:
        service.delete(category_id)
    except DomainError as exc:
        raise to_http(exc) from exc
