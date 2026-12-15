from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.exceptions import DomainError
from app.models import User
from app.repositories.user import UserRepository
from app.routers._errors import to_http
from app.schemas import LoginRequest, Token, UserCreate, UserOut
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    return AuthService(UserRepository(db))


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(
    payload: UserCreate,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    try:
        return service.register(payload)
    except DomainError as exc:
        raise to_http(exc) from exc


@router.post("/login", response_model=Token)
def login(
    payload: LoginRequest,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Token:
    try:
        token = service.authenticate(payload)
    except DomainError as exc:
        raise to_http(exc) from exc
    return Token(access_token=token)


@router.get("/me", response_model=UserOut)
def me(user: Annotated[User, Depends(get_current_user)]) -> User:
    return user
