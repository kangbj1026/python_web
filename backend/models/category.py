from backend.db.session import Base  # 공용 ORM Base 클래스를 불러옵니다.
from sqlalchemy import Boolean, Column, Integer, String  # 컬럼 타입들을 불러옵니다.
from sqlalchemy.orm import relationship  # 테이블 간 관계를 정의하는 함수를 불러옵니다.


class Category(Base):  # categories 테이블을 표현하는 ORM 모델 클래스입니다.
  __tablename__ = "categories"  # 실제 DB 테이블 이름을 지정합니다.

  id = Column(
      Integer, primary_key=True
  )  # 카테고리 고유 번호(기본 키) 컬럼입니다.
  name = Column(
      String(50), nullable=False
  )  # 카테고리 이름(최대 50자, 필수) 컬럼입니다.
  icon = Column(
      String(20), nullable=False, default="📦"
  )  # 카테고리 아이콘(기본값 '📦') 컬럼입니다.
  sort_order = Column(
      Integer, nullable=False, default=0
  )  # 화면 노출 정렬 순서 컬럼입니다.
  is_active = Column(
      Boolean, nullable=False, default=True
  )  # 노출 활성화 여부 컬럼입니다.

  products = relationship(
      "Product", back_populates="category"
  )  # Product 모델과 연결하고 반대쪽 속성 이름을 'category'로 맞춥니다.