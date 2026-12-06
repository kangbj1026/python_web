from backend.db.session import Base  # 공용 ORM Base 클래스를 불러옵니다.
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String  # 필요한 컬럼 타입과 외래 키 도구를 불러옵니다.
from sqlalchemy.orm import relationship  # 모델 간 관계를 연결하는 함수를 불러옵니다.


class Product(Base):  # products 테이블을 표현하는 ORM 모델 클래스입니다.
  __tablename__ = "products"  # 실제 DB 테이블 이름을 지정합니다.

  id = Column(Integer, primary_key=True)  # 상품 고유 번호(기본 키) 컬럼입니다.
  category_id = Column(
      Integer,  # 연결할 categories.id와 같은 정수 타입입니다.
      ForeignKey(
          "categories.id", ondelete="SET NULL"
      ),  # 카테고리가 삭제되면 상품의 category_id를 NULL로 바꿉니다.
      nullable=True,  # 카테고리가 없는 상품도 허용합니다.
  )
  name = Column(
      String(120), nullable=False
  )  # 상품명(최대 120자, 필수) 컬럼입니다.
  description = Column(
      String(255), nullable=False, default=""
  )  # 상품 설명(기본값 빈 문자열) 컬럼입니다.
  price = Column(
      Integer, nullable=False
  )  # 현재 판매가(정수 원 단위, 필수) 컬럼입니다.
  original_price = Column(
      Integer, nullable=True
  )  # 할인 전 정가(선택 값) 컬럼입니다.
  discount_rate = Column(
      Integer, nullable=True
  )  # 할인율(선택 값) 컬럼입니다.
  badge = Column(
      String(30), nullable=False, default="NEW"
  )  # 카드 상단 배지 문구(기본값 'NEW') 컬럼입니다.
  is_new = Column(
      Boolean, nullable=False, default=False
  )  # 신상품 노출 여부 컬럼입니다.
  is_recommended = Column(
      Boolean, nullable=False, default=False
  )  # 추천 상품 노출 여부 컬럼입니다.
  card_color = Column(
      String(20), nullable=False, default="#f1f5f9"
  )  # 상품 썸네일 배경 색상 코드 컬럼입니다.
  created_at = Column(DateTime)  # 상품 등록 일시 컬럼입니다.

  category = relationship(
      "Category", back_populates="products"
  )  # Category 모델과 연결하고 반대쪽 속성 이름을 'products'로 맞춥니다.