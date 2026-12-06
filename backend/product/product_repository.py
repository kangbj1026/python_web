from backend.db.session import SessionLocal, serialize_product  # 공용 DB 세션 팩토리와 상품 직렬화 함수를 불러옵니다.
from backend.models import Product  # 중앙 모델 패키지에서 Product 모델을 불러옵니다.


class ProductRepository:  # 상품 도메인 전용 DB 조회 레포지토리 클래스입니다.

	def __init__(self, session_factory=SessionLocal):  # 주입받은 세션 팩토리 또는 기본 공용 SessionLocal을 사용합니다.
		self.SessionLocal = session_factory  # 인스턴스 속성으로 세션 팩토리를 저장합니다.

	def get_all_products(self) -> list[dict]:  # 전체 상품 목록을 최신순으로 조회합니다.
		with self.SessionLocal() as session:  # 주입된 세션 팩토리로 세션을 열고 블록 종료 시 자동으로 닫습니다.
			rows = session.query(Product).order_by(Product.id.desc()).all()  # 상품 ID 내림차순(최신순)으로 전체 조회합니다.
			return [serialize_product(row) for row in rows]  # 세션 활성 상태에서 공용 직렬화 함수로 변환해 반환합니다.

	def get_product_by_id(self, product_id: int) -> dict | None:  # 기본키(ID)로 단건 상품을 조회합니다.
		with self.SessionLocal() as session:  # 예외 발생 시에도 안전하게 세션을 닫습니다.
			row = session.get(Product, product_id)  # 상품 ID 기준으로 단건 레코드를 조회합니다.
			return serialize_product(row) if row else None  # 존재하면 직렬화하고 없으면 None을 반환합니다.