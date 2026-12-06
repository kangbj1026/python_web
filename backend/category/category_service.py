from backend.category.category_repository import CategoryRepository


class CategoryService:

  def __init__(self, repository: CategoryRepository | None = None):
    self.repository = repository or CategoryRepository()

  def get_category_page_data(self, category_id: int | None = None) -> dict:
    categories = self.repository.get_categories_with_count() or []
    raw_products = self.repository.get_products_by_category(category_id) or []

    selected_category = None
    if category_id is not None:
      selected_category = next(
          (c for c in categories if c["id"] == category_id), None
      )

    products = [self._format_product(p) for p in raw_products]

    return {
        "categories": categories,
        "selected_category": selected_category,
        "products": products,
    }

  def _format_product(self, product: dict) -> dict:
    price_num = product.get("price") or 0
    original_num = product.get("original_price")

    formatted = dict(product)
    formatted["price"] = f"{price_num:,}원"
    formatted["original_price"] = (
        f"{original_num:,}원" if original_num else None
    )
    return formatted