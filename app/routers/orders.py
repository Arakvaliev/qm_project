from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin, get_current_user
from app.exceptions import DomainError
from app.models import Order, User
from app.repositories.cart import CartRepository
from app.repositories.order import OrderRepository
from app.routers._errors import to_http
from app.schemas import OrderConfirm, OrderCreate, OrderOut
from app.services.order import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


def get_order_service(db: Annotated[Session, Depends(get_db)]) -> OrderService:
    return OrderService(OrderRepository(db), CartRepository(db))


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(
    payload: OrderCreate,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> Order:
    try:
        return service.create(user, payload)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.get("", response_model=list[OrderOut])
def my_orders(
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> list[Order]:
    return service.list_for_user(user.id)


@router.get("/admin/all", response_model=list[OrderOut])
def all_orders(
    _admin: Annotated[User, Depends(get_current_admin)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> list[Order]:
    return service.list_all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> Order:
    try:
        return service.get_for_user(user.id, order_id)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.post("/{order_id}/confirm", response_model=OrderOut)
def confirm_order(
    order_id: int,
    payload: OrderConfirm,
    _admin: Annotated[User, Depends(get_current_admin)],
    service: Annotated[OrderService, Depends(get_order_service)],
) -> Order:
    try:
        return service.confirm(order_id, payload.delivery_date)
    except DomainError as exc:
        raise to_http(exc) from exc
