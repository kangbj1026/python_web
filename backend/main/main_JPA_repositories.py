from backend.db.session import SessionLocal  # 공용 DB 세션 팩토리를 불러옵니다.
from backend.models import Category, Product, Video  # 공용 ORM 모델들을 불러옵니다.
from sqlalchemy import func  # count 집계 함수를 사용하기 위해 불러옵니다.


class MainJPARepository:  # 메인 화면('/') 전용 데이터를 조회하는 레포지토리 클래스입니다.

  def __init__(self, session_factory=SessionLocal):  # 주입받은 세션 팩토리 또는 공용 SessionLocal을 사용합니다.
    self.SessionLocal = session_factory  # 인스턴스 속성에 세션 팩토리를 보관합니다.

  def get_categories_with_count(self) -> list[dict]:  # 메인 화면에 표시할 활성 카테고리와 상품 수를 조회합니다.
    with self.SessionLocal() as session:  # DB 세션을 열고 블록이 끝나면 닫습니다.
      rows = (  # 활성 카테고리별 상품 개수를 집계하는 쿼리입니다.
          session.query(  # 조회할 컬럼과 집계 컬럼을 지정합니다.
              Category.id,  # 카테고리 ID
              Category.name,  # 카테고리 이름
              Category.icon,  # 카테고리 아이콘
              Category.sort_order,  # 정렬 순서
              func.count(Product.id).label("product_count"),  # 카테고리별 상품 수
          )
          .outerjoin(Product, Product.category_id == Category.id)  # 상품이 없는 카테고리도 포함하기 위해 LEFT OUTER JOIN을 합니다.
          .filter(Category.is_active.is_(True))  # 활성 상태인 카테고리만 조회합니다.
          .group_by(  # 집계 함수 외의 선택 컬럼을 그룹으로 묶습니다.
              Category.id, Category.name, Category.icon, Category.sort_order
          )
          .order_by(Category.sort_order.asc(), Category.id.asc())  # 정렬 순서 오름차순, 같으면 ID 오름차순으로 정렬합니다.
          .all()  # 결과 행들을 모두 가져옵니다.
      )

    return [  # 서비스 계층에서 쓰기 편한 딕셔너리 리스트로 변환합니다.
        {
            "id": row.id,  # 카테고리 ID
            "name": row.name,  # 카테고리명
            "icon": row.icon,  # 아이콘
            "sort_order": row.sort_order,  # 정렬 순서
            "count": row.product_count,  # 상품 개수
        }
        for row in rows  # 조회 결과를 순회합니다.
    ]

  def get_videos(self) -> list[dict]:  # 메인 화면 영상/룩북 목록을 조회합니다.
    with self.SessionLocal() as session:  # DB 세션을 엽니다.
      rows = (  # 대표 영상 우선, 그다음 정렬 순서와 ID 순으로 조회합니다.
          session.query(Video)  # Video 테이블을 조회합니다.
          .order_by(Video.is_main.desc(), Video.sort_order.asc(), Video.id.asc())  # 메인 영상 먼저, 정렬 순서 오름차순으로 정렬합니다.
          .all()  # 모든 영상 레코드를 가져옵니다.
      )

    return [  # Video ORM 객체를 딕셔너리 리스트로 변환합니다.
        {
            "id": v.id,  # 영상 ID
            "title": v.title,  # 영상 제목
            "subtitle": v.subtitle,  # 영상 부제목
            "duration": v.duration,  # 재생 시간
            "badge": v.badge,  # 배지 문구
            "is_main": v.is_main,  # 메인 영상 여부
            "sort_order": v.sort_order,  # 정렬 순서
        }
        for v in rows  # 조회된 영상들을 순회합니다.
    ]

  def get_new_products(self, limit: int = 4) -> list[dict]:  # 메인 화면 신상품 섹션용 상품을 조회합니다.
    with self.SessionLocal() as session:  # DB 세션을 엽니다.
      rows = (  # 신상품 플래그가 True인 상품을 최신순으로 limit개만큼 가져옵니다.
          session.query(Product)  # Product 테이블을 조회합니다.
          .filter(Product.is_new.is_(True))  # 신상품으로 표시된 항목만 필터링합니다.
          .order_by(Product.created_at.desc(), Product.id.desc())  # 최신 등록순으로 정렬합니다.
          .limit(limit)  # 지정한 개수(기본 4개)로 제한합니다.
          .all()  # 결과를 리스트로 가져옵니다.
      )
    return self._map_products(rows)  # 공통 매핑 헬퍼로 딕셔너리 리스트를 만들어 반환합니다.

  def get_recommended_products(self, limit: int = 4) -> list[dict]:  # 메인 화면 추천 상품 섹션용 상품을 조회합니다.
    with self.SessionLocal() as session:  # DB 세션을 엽니다.
      rows = (  # 추천 상품 플래그가 True인 상품을 ID순으로 limit개만큼 가져옵니다.
          session.query(Product)  # Product 테이블을 조회합니다.
          .filter(Product.is_recommended.is_(True))  # 추천 상품으로 표시된 항목만 필터링합니다.
          .order_by(Product.id.asc())  # 상품 ID 오름차순으로 정렬합니다.
          .limit(limit)  # 지정한 개수(기본 4개)로 제한합니다.
          .all()  # 결과를 리스트로 가져옵니다.
      )
    return self._map_products(rows)  # 딕셔너리 리스트로 변환해 반환합니다.

  def _map_products(self, rows: list[Product]) -> list[dict]:  # Product 리스트를 화면용 딕셔너리 리스트로 변환합니다.
    return [
        {
            "id": p.id,  # 상품 ID
            "name": p.name,  # 상품명
            "desc": p.description,  # 상품 설명
            "price": p.price,  # 판매가
            "original_price": p.original_price,  # 정가
            "discount_rate": p.discount_rate,  # 할인율
            "badge": p.badge,  # 배지 문구
            "color": p.card_color or "#f1f5f9",  # 썸네일 배경색(없으면 기본 연회색)
        }
        for p in rows  # 전달받은 상품 목록을 순회합니다.
    ]

  def get_products_by_category(  # 카테고리별(또는 전체) 상품 목록을 조회하는 메서드입니다.
      self, category_id: int | None = None
  ) -> list[dict]:  # category_id가 None이면 전체 상품, 정수면 해당 카테고리 상품을 반환합니다.
    with self.SessionLocal() as session:  # DB 세션을 열고 블록이 끝나면 자동으로 닫습니다.
      query = session.query(
          Product
      )  # Product 테이블을 대상으로 기본 쿼리를 만듭니다.
      if (
          category_id is not None
      ):  # category_id 값이 전달된 경우에만 필터를 적용합니다.
        query = query.filter(
            Product.category_id == category_id
        )  # 해당 카테고리에 속한 상품만 걸러냅니다.

      rows = query.order_by(
          Product.created_at.desc(), Product.id.desc()
      ).all()  # 최신 등록순(동일 시각이면 ID 내림차순)으로 조회합니다.
      mapped = self._map_products(
          rows
      )  # 조회된 Product 객체들을 딕셔너리 리스트로 변환합니다.
      return (
          mapped if mapped is not None else []
      )  # 결과가 None이면 빈 리스트를 반환해 안전성을 높입니다.