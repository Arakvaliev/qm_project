from sqlalchemy.orm import Session

from app.models import Category, Product


class CategoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self) -> list[Category]:
        return self.db.query(Category).order_by(Category.id).all()

    def get(self, category_id: int) -> Category | None:
        return self.db.get(Category, category_id)

    def get_by_name(self, name: str) -> Category | None:
        return self.db.query(Category).filter(Category.name == name).first()

    def add(self, category: Category) -> Category:
        self.db.add(category)
        return category

    def detach_products(self, category_id: int) -> None:
        self.db.query(Product).filter(Product.category_id == category_id).update(
            {Product.category_id: None}
        )

    def delete(self, category: Category) -> None:
        self.db.delete(category)

    def commit(self) -> None:
        self.db.commit()

    def refresh(self, category: Category) -> Category:
        self.db.refresh(category)
        return category
