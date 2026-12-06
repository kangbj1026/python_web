from backend.category.category_repository import CategoryRepository  # 카테고리 DB 조회를 담당하는 레포지토리를 불러옵니다.
from backend.product.product_service import ProductService  # 상품 포맷팅 로직을 쓰기 위해 ProductService를 불러옵니다.

product_service = ProductService()  # 상품 데이터를 가공할 서비스 인스턴스를 생성합니다(불필요한 세미콜론 제거).


class CategoryService:  # 카테고리 페이지 데이터를 조합하는 서비스 클래스입니다.

	def __init__(self, repository: CategoryRepository | None = None):  # 레포지토리를 주입받거나 기본 인스턴스를 생성합니다.
		self.repository = repository or CategoryRepository()  # 사용할 카테고리 레포지토리를 보관합니다.

	def get_category_page_data(self, category_id: int | None = None) -> dict:  # 카테고리 화면에 필요한 데이터를 구성해 반환합니다.
		categories = self.repository.get_categories_with_count() or []  # 상품 수가 포함된 전체 카테고리 목록을 조회합니다.
		raw_products = self.repository.get_products_by_category(category_id) or []  # 선택된 카테고리(또는 전체)의 상품 목록을 조회합니다.

		selected_category = None  # 현재 선택된 카테고리 정보를 담을 변수입니다.
		if category_id is not None:  # category_id가 지정된 경우에만 일치하는 카테고리를 찾습니다.
			selected_category = next(  # 조건에 맞는 첫 번째 카테고리를 찾고 없으면 None을 반환합니다.
				(c for c in categories if c["id"] == category_id), None
			)

		products = [product_service._format_product(p) for p in raw_products]  # 조회된 상품 목록을 화면용 형태로 가공합니다.

		return {  # 라우트 템플릿 렌더링에 넘길 딕셔너리를 반환합니다.
			"categories": categories,  # 전체 카테고리 목록
			"selected_category": selected_category,  # 선택된 카테고리 정보
			"products": products,  # 가공된 상품 목록
		}