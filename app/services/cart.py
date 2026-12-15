from dataclasses import dataclass

from app.exceptions import BadRequestError, NotFoundError
from app.models import Cart, CartItem, Product
from app.repositories.cart import CartRepository
from app.repositories.product import ProductRepository
from app.schemas import CartItemAdd, CartItemOut


@dataclass
class CartView:
    items: list[CartItemOut]
    total: float


class CartService:
    def __init__(self, repo: CartRepository, product_repo: ProductRepository) -> None:
        self.repo = repo
        self.product_repo = product_repo

    def _get_or_create(self, user_id: int) -> Cart:
        cart = self.repo.get_for_user(user_id)
        if not cart:
            cart = Cart(user_id=user_id)
            self.repo.add(cart)
            self.repo.commit()
            self.repo.refresh(cart)
        return cart

    def _serialize(self, cart: Cart) -> CartView:
        items: list[CartItemOut] = []
        total = 0.0
        for it in cart.items:
            subtotal = it.product.price * it.quantity
            total += subtotal
            items.append(
                CartItemOut(
                    product_id=it.product_id,
                    name=it.product.name,
                    unit_price=it.product.price,
                    quantity=it.quantity,
                    subtotal=round(subtotal, 2),
                )
            )
        return CartView(items=items, total=round(total, 2))

    def view(self, user_id: int) -> CartView:
        return self._serialize(self._get_or_create(user_id))

    def add_item(self, user_id: int, payload: CartItemAdd) -> CartView:
        product: Product | None = self.product_repo.get(payload.product_id)
        if not product:
            raise NotFoundError("Product not found")
        if product.stock < payload.quantity:
            raise BadRequestError("Not enough stock")

        cart = self._get_or_create(user_id)

        existing = next(
            (i for i in cart.items if i.product_id == payload.product_id), None
        )
        if existing:
            new_qty = existing.quantity + payload.quantity
            if product.stock < new_qty:
                raise BadRequestError("Not enough stock")
            existing.quantity = new_qty
        else:
            cart.items.append(
                CartItem(
                    product_id=payload.product_id,
                    quantity=payload.quantity,
                )
            )

        self.repo.commit()
        self.repo.refresh(cart)
        return self._serialize(cart)

    def remove_item(self, user_id: int, product_id: int) -> CartView:
        cart = self.repo.get_for_user(user_id)
        if not cart:
            raise NotFoundError("Cart is empty")
        item = next((i for i in cart.items if i.product_id == product_id), None)
        if not item:
            raise NotFoundError("Item not in cart")
        self.repo.remove_item(cart, item)
        self.repo.commit()
        self.repo.refresh(cart)
        return self._serialize(cart)

    def clear(self, user_id: int) -> None:
        cart = self.repo.get_for_user(user_id)
        if cart:
            self.repo.clear(cart)
            self.repo.commit()
