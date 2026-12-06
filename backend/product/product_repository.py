from backend.db.session import SessionLocal  # 공용 DB 세션 팩토리를 불러옵니다.
from backend.models import Product  # 공용 ORM 모델 Product를 불러옵니다.


class ProductRepository:  # 상품 도메인 전용 DB 조회 레포지토리 클래스입니다.

  def __init__(self, session_factory=SessionLocal):  # 주입받은 세션 팩토리 또는 기본 공용 SessionLocal을 사용합니다.
    self.SessionLocal = session_factory  # 인스턴스 변수에 세션 팩토리를 저장합니다.

  def get_all_products(self) -> list[dict]:  # 전체 상품 목록을 최신순으로 조회합니다.
    with self.SessionLocal() as session:  # 블록 종료 시 자동 닫히는 DB 세션을 엽니다.
      rows = (  # 전체 상품을 정렬해서 조회하는 쿼리입니다.
          session.query(Product)  # Product 테이블을 대상으로 쿼리를 시작합니다.
          .order_by(Product.created_at.desc(), Product.id.desc())  # 최근 등록순(동일 시각이면 ID 내림차순)으로 정렬합니다.
          .all()  # 조건에 맞는 모든 레코드를 리스트로 가져옵니다.
      )
      return [self._to_dict(p) for p in rows]  # 각 Product 객체를 딕셔너리로 변환해 반환합니다.

  def get_product_by_id(self, product_id: int) -> dict | None:  # 상품 ID로 단건 상세 정보를 조회합니다.
    with self.SessionLocal() as session:  # 자동 종료되는 DB 세션을 엽니다.
      product = (  # 기본 키(id)가 일치하는 상품 한 건을 찾습니다.
          session.query(Product).filter(Product.id == product_id).first()
      )
      return (  # 상품이 있으면 딕셔너리로 변환하고, 없으면 None을 반환합니다.
          self._to_dict(product) if product else None
      )

  def _to_dict(self, p: Product) -> dict:  # Product ORM 객체를 서비스/템플릿용 딕셔너리로 변환합니다.
    return {
        "id": p.id,  # 상품 ID
        "category_id": p.category_id,  # 소속 카테고리 ID
        "name": p.name,  # 상품명
        "desc": p.description,  # 상품 설명
        "price": p.price,  # 판매가
        "original_price": p.original_price,  # 정가
        "discount_rate": p.discount_rate,  # 할인율
        "badge": p.badge,  # 배지 문구
        "color": p.card_color or "#f1f5f9",  # 썸네일 배경색(없으면 기본 연회색)
    }