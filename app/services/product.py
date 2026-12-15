from app.exceptions import BadRequestError, NotFoundError
from app.models import Product
from app.repositories.category import CategoryRepository
from app.repositories.product import ProductRepository
from app.schemas import ProductCreate, ProductUpdate


class ProductService:
    def __init__(
        self, repo: ProductRepository, category_repo: CategoryRepository
    ) -> None:
        self.repo = repo
        self.category_repo = category_repo

    def list(
        self,
        category_id: int | None = None,
        search: str | None = None,
    ) -> list[Product]:
        return self.repo.list(category_id=category_id, search=search)

    def get(self, product_id: int) -> Product:
        product = self.repo.get(product_id)
        if not product:
            raise NotFoundError("Product not found")
        return product

    def create(self, payload: ProductCreate) -> Product:
        if payload.category_id is not None and not self.category_repo.get(
            payload.category_id
        ):
            raise BadRequestError("Category not found")
        product = Product(**payload.model_dump())
        self.repo.add(product)
        self.repo.commit()
        return self.repo.refresh(product)

    def update(self, product_id: int, payload: ProductUpdate) -> Product:
        product = self.repo.get(product_id)
        if not product:
            raise NotFoundError("Product not found")
        data = payload.model_dump(exclude_unset=True)
        if data.get("category_id") is not None and not self.category_repo.get(
            data["category_id"]
        ):
            raise BadRequestError("Category not found")
        for k, v in data.items():
            setattr(product, k, v)
        self.repo.commit()
        return self.repo.refresh(product)

    def delete(self, product_id: int) -> None:
        product = self.repo.get(product_id)
        if not product:
            raise NotFoundError("Product not found")
        self.repo.delete(product)
        self.repo.commit()
