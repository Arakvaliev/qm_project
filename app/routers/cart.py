from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.exceptions import DomainError
from app.models import User
from app.repositories.cart import CartRepository
from app.repositories.product import ProductRepository
from app.routers._errors import to_http
from app.schemas import CartItemAdd, CartOut
from app.services.cart import CartService, CartView

router = APIRouter(prefix="/cart", tags=["cart"])


def get_cart_service(db: Annotated[Session, Depends(get_db)]) -> CartService:
    return CartService(CartRepository(db), ProductRepository(db))


def _to_schema(view: CartView) -> CartOut:
    return CartOut(items=view.items, total=view.total)


@router.get("", response_model=CartOut)
def get_cart(
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CartService, Depends(get_cart_service)],
) -> CartOut:
    return _to_schema(service.view(user.id))


@router.post("/items", response_model=CartOut, status_code=status.HTTP_201_CREATED)
def add_item(
    payload: CartItemAdd,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CartService, Depends(get_cart_service)],
) -> CartOut:
    try:
        return _to_schema(service.add_item(user.id, payload))
    except DomainError as exc:
        raise to_http(exc) from exc


@router.delete("/items/{product_id}", response_model=CartOut)
def remove_item(
    product_id: int,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CartService, Depends(get_cart_service)],
) -> CartOut:
    try:
        return _to_schema(service.remove_item(user.id, product_id))
    except DomainError as exc:
        raise to_http(exc) from exc


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[CartService, Depends(get_cart_service)],
) -> None:
    service.clear(user.id)
