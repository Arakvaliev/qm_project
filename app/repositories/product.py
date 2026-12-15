from sqlalchemy.orm import Session

from app.models import Product


class ProductRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(
        self,
        category_id: int | None = None,
        search: str | None = None,
    ) -> list[Product]:
        q = self.db.query(Product)
        if category_id is not None:
            q = q.filter(Product.category_id == category_id)
        if search:
            q = q.filter(Product.name.ilike(f"%{search}%"))
        return q.order_by(Product.id).all()

    def get(self, product_id: int) -> Product | None:
        return self.db.get(Product, product_id)

    def add(self, product: Product) -> Product:
        self.db.add(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, product: Product) -> Product:
        self.db.refresh(product)
        return product
