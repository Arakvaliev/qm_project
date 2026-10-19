from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_admin, get_current_user
from app.models import Order, OrderItem, OrderStatus, User
from app.schemas import OrderConfirm, OrderCreate, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    cart = user.cart
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    order = Order(user_id=user.id, address=payload.address, status=OrderStatus.draft, total=0.0)
    total = 0.0
    for ci in cart.items:
        product = ci.product
        if product.stock < ci.quantity:
            raise HTTPException(status_code=400,
                                detail=f"Not enough stock for {product.name}")
        product.stock -= ci.quantity
        unit_price = product.price
        total += unit_price * ci.quantity
        order.items.append(OrderItem(
            product_id=product.id,
            product_name=product.name,
            unit_price=unit_price,
            quantity=ci.quantity,
        ))
    order.total = round(total, 2)
    cart.items.clear()  # очистить корзину
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("", response_model=list[OrderOut])
def my_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (db.query(Order)
            .filter(Order.user_id == user.id)
            .order_by(Order.id.desc())
            .all())


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, user: User = Depends(get_current_user),
              db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return order


# ---------- Admin endpoints ----------
@router.get("/admin/all", response_model=list[OrderOut])
def all_orders(_: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    return db.query(Order).order_by(Order.id.desc()).all()


@router.post("/{order_id}/confirm", response_model=OrderOut)
def confirm_order(order_id: int, payload: OrderConfirm,
                  _: User = Depends(get_current_admin),
                  db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status != OrderStatus.draft:
        raise HTTPException(status_code=400, detail="Order already confirmed")
    order.status = OrderStatus.placed
    order.delivery_date = payload.delivery_date
    db.commit()
    db.refresh(order)
    return order