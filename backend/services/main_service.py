from backend.repositories.main_JPA_repositories import MainJPARepository

class MainService:
  """메인 쇼핑몰 화면 비즈니스·가공 서비스"""

  def __init__(self, repository=None):
    # SQL 방식으로 되돌리려면 MainRepository()로 변경 가능
    self.repository = repository or MainJPARepository()

  def get_home_data(self) -> dict:
    categories = self.repository.get_categories_with_count()
    videos = self.repository.get_videos()
    new_products = [
        self._format_product(p) for p in self.repository.get_new_products(4)
    ]
    recommended_products = [
        self._format_product(p)
        for p in self.repository.get_recommended_products(4)
    ]

    return {
        "categories": categories,
        "videos": videos,
        "new_products": new_products,
        "recommended_products": recommended_products,
    }

  def _format_product(self, product: dict) -> dict:
    price_num = product["price"] or 0
    original_num = product.get("original_price")
    discount_num = product.get("discount_rate")

    return {
        "id": product["id"],
        "name": product["name"],
        "desc": product["desc"],
        "price": f"{price_num:,}원",
        "original_price": (
            f"{original_num:,}원" if original_num is not None else None
        ),
        "discount": f"{discount_num}%" if discount_num is not None else None,
        "badge": product["badge"],
        "color": product["color"],
    }