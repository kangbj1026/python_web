from backend.product.product_repository import ProductRepository


class ProductService:

  def __init__(self, repository: ProductRepository | None = None):
    self.repository = repository or ProductRepository()

  def get_all_products(self) -> list[dict]:
    raw_products = self.repository.get_all_products() or []
    return [self._format_product(p) for p in raw_products]

  def get_product_detail(self, product_id: int) -> dict | None:
    product = self.repository.get_product_by_id(product_id)
    if not product:
      return None
    return self._format_product(product)

  def _format_product(self, product: dict) -> dict:
    price_num = product.get("price") or 0
    original_num = product.get("original_price")

    formatted = dict(product)
    formatted["price"] = f"{price_num:,}원"
    formatted["original_price"] = (
        f"{original_num:,}원" if original_num else None
    )
    return formatted