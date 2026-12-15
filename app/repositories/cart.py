from sqlalchemy.orm import Session

from app.models import Cart, CartItem


class CartRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_for_user(self, user_id: int) -> Cart | None:
        return self.db.query(Cart).filter(Cart.user_id == user_id).first()

    def add(self, cart: Cart) -> Cart:
        self.db.add(cart)
        self.db.flush()
        return cart

    def remove_item(self, cart: Cart, item: CartItem) -> None:
        cart.items.remove(item)

    def clear(self, cart: Cart) -> None:
        cart.items.clear()

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, cart: Cart) -> Cart:
        self.db.refresh(cart)
        return cart
