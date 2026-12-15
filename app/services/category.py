from app.exceptions import ConflictError, NotFoundError
from app.models import Category
from app.repositories.category import CategoryRepository
from app.schemas import CategoryCreate


class CategoryService:
    def __init__(self, repo: CategoryRepository) -> None:
        self.repo = repo

    def list(self) -> list[Category]:
        return self.repo.list_all()

    def create(self, payload: CategoryCreate) -> Category:
        if self.repo.get_by_name(payload.name):
            raise ConflictError("Category already exists")
        cat = Category(name=payload.name)
        self.repo.add(cat)
        self.repo.commit()
        return self.repo.refresh(cat)

    def delete(self, category_id: int) -> None:
        cat = self.repo.get(category_id)
        if not cat:
            raise NotFoundError("Category not found")
        self.repo.detach_products(category_id)
        self.repo.delete(cat)
        self.repo.commit()
