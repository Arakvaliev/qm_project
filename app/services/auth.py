from app.config import settings
from app.exceptions import ConflictError, ForbiddenError, UnauthorizedError
from app.models import Cart, User, UserRole
from app.repositories.user import UserRepository
from app.schemas import LoginRequest, UserCreate
from app.security import create_access_token, hash_password, verify_password


class AuthService:
    def __init__(self, repo: UserRepository) -> None:
        self.repo = repo

    def register(self, payload: UserCreate) -> User:
        if self.repo.get_by_email(payload.email):
            raise ConflictError("Email already registered")

        if (
            payload.role == UserRole.admin
            and payload.admin_password != settings.ADMIN_REGISTRATION_PASSWORD
        ):
            raise ForbiddenError("Invalid admin password")

        user = User(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=payload.role,
        )
        self.repo.add(user)
        user.cart = Cart(user_id=user.id)
        self.repo.commit()
        return self.repo.refresh(user)

    def authenticate(self, payload: LoginRequest) -> str:
        user = self.repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedError("Invalid credentials")
        return create_access_token(subject=user.email, role=user.role.value)
