from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Cart, CartItem, Product, User
from app.schemas import CartItemAdd, CartItemOut, CartOut

router = APIRouter(prefix="/cart", tags=["cart"])


def _serialize_cart(cart: Cart) -> CartOut:
    items = []
    total = 0.0
    for it in cart.items:
        subtotal = it.product.price * it.quantity
        total += subtotal
        items.append(CartItemOut(
            product_id=it.product_id,
            name=it.product.name,
            unit_price=it.product.price,
            quantity=it.quantity,
            subtotal=round(subtotal, 2),
        ))
    return CartOut(items=items, total=round(total, 2))


@router.get("", response_model=CartOut)
def get_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    cart = user.cart
    if not cart:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return _serialize_cart(cart)


@router.post("/items", response_model=CartOut, status_code=status.HTTP_201_CREATED)
def add_item(payload: CartItemAdd, user: User = Depends(get_current_user),
             db: Session = Depends(get_db)):
    product = db.get(Product, payload.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock < payload.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock")

    cart = user.cart or Cart(user_id=user.id)
    if not user.cart:
        db.add(cart)
        db.flush()

    existing = next((i for i in cart.items if i.product_id == payload.product_id), None)
    if existing:
        new_qty = existing.quantity + payload.quantity
        if product.stock < new_qty:
            raise HTTPException(status_code=400, detail="Not enough stock")
        existing.quantity = new_qty
    else:
        cart.items.append(CartItem(product_id=payload.product_id, quantity=payload.quantity))

    db.commit()
    db.refresh(cart)
    return _serialize_cart(cart)


@router.delete("/items/{product_id}", response_model=CartOut)
def remove_item(product_id: int, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    cart = user.cart
    if not cart:
        raise HTTPException(status_code=404, detail="Cart is empty")
    item = next((i for i in cart.items if i.product_id == product_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item not in cart")
    cart.items.remove(item)
    db.commit()
    db.refresh(cart)
    return _serialize_cart(cart)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.cart:
        user.cart.items.clear()
        db.commit()
    return None