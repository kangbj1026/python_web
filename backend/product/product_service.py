from backend.product.product_repository import ProductRepository  # 상품 DB 조회를 담당하는 레포지토리를 불러옵니다.


class ProductService:  # 상품 목록 및 상세 화면용 데이터를 가공하는 서비스 클래스입니다.

	def __init__(self, repository: ProductRepository | None = None):  # 레포지토리를 주입받거나 기본 인스턴스를 생성합니다.
		self.repository = repository or ProductRepository()  # 인스턴스 속성으로 레포지토리를 저장합니다.

	def get_all_products(self) -> list[dict]:  # 전체 상품 목록을 화면용 형태로 가공해 반환합니다.
		raw_products = self.repository.get_all_products() or []  # 레포지토리에서 전체 상품 목록을 조회합니다.
		return [self._format_product(p) for p in raw_products]  # 각 상품 데이터를 화면 출력용으로 가공해 반환합니다.

	def get_product_detail(self, product_id: int) -> dict | None:  # 단건 상품 상세 데이터를 조회해 가공 후 반환합니다.
		product = self.repository.get_product_by_id(product_id)  # 상품 ID로 단건 상품 데이터를 조회합니다.
		if not product:  # 해당 상품이 없으면 None을 반환합니다.
			return None
		return self._format_product(product)  # 조회된 상품 데이터를 화면 출력용으로 가공해 반환합니다.

	def _format_product(self, product: dict) -> dict:  # 인스턴스 메서드이므로 첫 번째 인자로 self를 받습니다.
		formatted = dict(product)  # 원본 딕셔너리를 보존하기 위해 복사합니다.
		raw_price = formatted.get("price")  # 기존 price 값을 가져옵니다.
		print(f"Debug: Raw price for product ID {formatted.get('id')}: {raw_price}")  # 디버그용 출력
		if isinstance(raw_price, (int, float)):  # 숫자 타입인 경우
			formatted["price"] = f"{int(raw_price):,}원"  # 천 단위 콤마와 '원'을 붙입니다.
		elif isinstance(raw_price, str):  # 문자열 타입인 경우
			cleaned = raw_price.replace("원", "").replace(",", "").strip()  # 단위와 쉼표를 제거합니다.
			if cleaned.isdigit():  # 순수 숫자 문자열이면 정수로 변환해 포맷팅합니다.
				formatted["price"] = f"{int(cleaned):,}원"
			else:  # 이미 '10,000원' 형태이거나 일반 문자열이면 그대로 유지합니다.
				formatted["price"] = raw_price.strip()
		elif raw_price is None:  # 값이 없으면 빈 문자열로 처리합니다.
			formatted["price"] = ""

		return formatted  # 가공된 상품 딕셔너리를 반환합니다.