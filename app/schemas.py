from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models import OrderStatus, UserRole


# ---------- Auth / users ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    role: UserRole = UserRole.buyer
    admin_password: str | None = None  # обязателен, если role == admin


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---------- Category ----------
class CategoryCreate(BaseModel):
    name: str


class CategoryOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# ---------- Product ----------
class ProductCreate(BaseModel):
    name: str
    description: str = ""
    price: float = Field(ge=0)
    stock: int = Field(ge=0, default=0)
    manufacturer: str = ""
    category_id: int | None = None


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)
    manufacturer: str | None = None
    category_id: int | None = None


class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int
    manufacturer: str
    category_id: int | None

    class Config:
        from_attributes = True


# ---------- Cart ----------
class CartItemAdd(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, default=1)


class CartItemOut(BaseModel):
    product_id: int
    name: str
    unit_price: float
    quantity: int
    subtotal: float


class CartOut(BaseModel):
    items: list[CartItemOut]
    total: float


# ---------- Orders ----------
class OrderCreate(BaseModel):
    address: str = Field(min_length=3)


class OrderItemOut(BaseModel):
    product_id: int | None
    product_name: str
    unit_price: float
    quantity: int

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    status: OrderStatus
    address: str
    total: float
    created_at: datetime
    delivery_date: datetime | None
    items: list[OrderItemOut]

    class Config:
        from_attributes = True


class OrderConfirm(BaseModel):
    delivery_date: datetime
