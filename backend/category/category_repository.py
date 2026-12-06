from backend.db.session import SessionLocal  # 공용 DB 세션 팩토리를 직접 불러옵니다.
from backend.models import Category, Product  # 공용 ORM 모델 Category, Product를 불러옵니다.
from sqlalchemy import func  # count 같은 SQL 집계 함수를 쓰기 위해 불러옵니다.


class CategoryRepository:  # 카테고리 도메인 전용 DB 조회 레포지토리 클래스입니다.

  def __init__(self, session_factory=SessionLocal):  # 세션 팩토리를 주입받거나 기본 공용 SessionLocal을 씁니다.
    self.SessionLocal = session_factory  # 인스턴스 속성으로 세션 팩토리를 저장합니다.

  def get_categories_with_count(self) -> list[dict]:  # 활성 카테고리 목록과 카테고리별 상품 개수를 조회합니다.
    with self.SessionLocal() as session:  # 블록이 끝나면 자동으로 닫히는 DB 세션을 엽니다.
      rows = (  # 카테고리별 상품 수를 집계하는 쿼리를 구성합니다.
          session.query(  # 조회할 컬럼과 집계 표현식을 지정합니다.
              Category.id,  # 카테고리 ID
              Category.name,  # 카테고리 이름
              Category.icon,  # 카테고리 아이콘
              Category.sort_order,  # 정렬 순서
              func.count(Product.id).label("product_count"),  # 연결된 상품 개수(별칭 product_count)
          )
          .outerjoin(Product, Product.category_id == Category.id)  # 상품이 0개인 카테고리도 남기기 위해 LEFT OUTER JOIN을 합니다.
          .filter(Category.is_active.is_(True))  # 활성화된 카테고리만 필터링합니다.
          .group_by(  # 집계 함수(count) 외 선택된 컬럼들을 그룹화합니다.
              Category.id, Category.name, Category.icon, Category.sort_order
          )
          .order_by(Category.sort_order.asc(), Category.id.asc())  # 정렬 순서 오름차순, 같으면 ID 오름차순으로 정렬합니다.
          .all()  # 쿼리 결과를 모두 가져옵니다.
      )
      return [  # 템플릿/서비스에서 쓰기 쉬운 딕셔너리 리스트로 변환해 반환합니다.
          {
              "id": row.id,  # 카테고리 ID
              "name": row.name,  # 카테고리명
              "icon": row.icon,  # 아이콘
              "sort_order": row.sort_order,  # 정렬 순서
              "count": row.product_count,  # 해당 카테고리의 상품 수
          }
          for row in rows  # 조회된 각 행을 순회합니다.
      ]

  def get_products_by_category(self, category_id: int | None = None) -> list[dict]:  # 카테고리별(또는 전체) 상품 목록을 조회합니다.
    with self.SessionLocal() as session:  # 자동 종료되는 DB 세션을 엽니다.
      query = session.query(Product)  # Product 테이블 기준 기본 쿼리를 만듭니다.
      if category_id is not None:  # 특정 category_id가 넘어온 경우에만 필터 조건을 추가합니다.
        query = query.filter(Product.category_id == category_id)  # 해당 카테고리에 속한 상품만 걸러냅니다.

      rows = query.order_by(Product.created_at.desc(), Product.id.desc()).all()  # 최신 등록순(동일 시점엔 ID 내림차순)으로 조회합니다.
      return [  # 상품 ORM 객체들을 딕셔너리 리스트로 변환해 반환합니다.
          {
              "id": p.id,  # 상품 ID
              "name": p.name,  # 상품명
              "desc": p.description,  # 상품 설명
              "price": p.price,  # 판매가
              "original_price": p.original_price,  # 정가
              "discount_rate": p.discount_rate,  # 할인율
              "badge": p.badge,  # 배지 문구
              "color": p.card_color or "#f1f5f9",  # 카드 배경색(없으면 기본 연회색)
          }
          for p in rows  # 조회된 상품 객체들을 순회합니다.
      ]