from datetime import datetime

from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models import Cart, Order, OrderItem, OrderStatus, Product, User
from app.repositories.cart import CartRepository
from app.repositories.order import OrderRepository
from app.schemas import OrderCreate


class OrderService:
    def __init__(self, repo: OrderRepository, cart_repo: CartRepository) -> None:
        self.repo = repo
        self.cart_repo = cart_repo

    def create(self, user: User, payload: OrderCreate) -> Order:
        cart: Cart | None = self.cart_repo.get_for_user(user.id)
        if not cart or not cart.items:
            raise BadRequestError("Cart is empty")

        order = Order(
            user_id=user.id,
            address=payload.address,
            status=OrderStatus.draft,
            total=0.0,
        )
        total = 0.0
        for ci in cart.items:
            product: Product = ci.product
            if product.stock < ci.quantity:
                raise BadRequestError(f"Not enough stock for {product.name}")
            product.stock -= ci.quantity
            unit_price = product.price
            total += unit_price * ci.quantity
            order.items.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    unit_price=unit_price,
                    quantity=ci.quantity,
                )
            )
        order.total = round(total, 2)
        self.cart_repo.clear(cart)
        self.repo.add(order)
        self.repo.commit()
        return self.repo.refresh(order)

    def list_for_user(self, user_id: int) -> list[Order]:
        return self.repo.list_by_user(user_id)

    def get_for_user(self, user_id: int, order_id: int) -> Order:
        order = self.repo.get(order_id)
        if not order:
            raise NotFoundError("Order not found")
        if order.user_id != user_id:
            raise ForbiddenError("Access denied")
        return order

    def list_all(self) -> list[Order]:
        return self.repo.list_all()

    def confirm(self, order_id: int, delivery_date: datetime) -> Order:
        order = self.repo.get(order_id)
        if not order:
            raise NotFoundError("Order not found")
        if order.status != OrderStatus.draft:
            raise BadRequestError("Order already confirmed")
        order.status = OrderStatus.placed
        order.delivery_date = delivery_date
        self.repo.commit()
        return self.repo.refresh(order)
