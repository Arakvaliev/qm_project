from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models import UserRole, OrderStatus


# ---------- Auth / users ----------
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    role: UserRole = UserRole.buyer
    admin_password: Optional[str] = None  # обязателен, если role == admin


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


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
    category_id: Optional[int] = None


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, ge=0)
    stock: Optional[int] = Field(default=None, ge=0)
    manufacturer: Optional[str] = None
    category_id: Optional[int] = None


class ProductOut(BaseModel):
    id: int
    name: str
    description: str
    price: float
    stock: int
    manufacturer: str
    category_id: Optional[int]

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
    product_id: Optional[int]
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
    delivery_date: Optional[datetime]
    items: list[OrderItemOut]

    class Config:
        from_attributes = True


class OrderConfirm(BaseModel):
    delivery_date: datetime