from sqlalchemy.orm import Session

from app.models import Order


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, order_id: int) -> Order | None:
        return self.db.get(Order, order_id)

    def list_by_user(self, user_id: int) -> list[Order]:
        return (
            self.db.query(Order)
            .filter(Order.user_id == user_id)
            .order_by(Order.id.desc())
            .all()
        )

    def list_all(self) -> list[Order]:
        return self.db.query(Order).order_by(Order.id.desc()).all()

    def add(self, order: Order) -> Order:
        self.db.add(order)
        return order

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, order: Order) -> Order:
        self.db.refresh(order)
        return order
