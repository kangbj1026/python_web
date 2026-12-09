from backend.db.session import Base  # 공용 ORM Base 클래스를 불러옵니다.
from sqlalchemy import (  # 필요한 컬럼 타입과 제약/외래 키 도구를 불러옵니다.
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship  # 모델 간 관계를 연결하는 함수를 불러옵니다.


class Product( Base ):  # products 테이블을 표현하는 ORM 모델 클래스입니다.
  __tablename__ = "products"  # 실제 DB 테이블 이름을 지정합니다.
  __table_args__ = (  # 테이블 코멘트를 DB 메타데이터에 기록합니다.
      { "comment": "상품 정보 테이블" },
  )

  id = Column( Integer, primary_key=True, comment="상품 고유 번호(기본 키)" )  # 상품 기본 키 컬럼입니다.
  category_id = Column(  # 연결할 categories.id 외래 키 컬럼입니다.
      Integer,
      ForeignKey( "categories.id", ondelete="SET NULL" ),  # 카테고리 삭제 시 상품의 category_id를 NULL로 처리합니다.
      nullable=True,  # 카테고리가 없는 상품도 허용합니다.
      comment="카테고리 고유 번호(외래 키)",
  )
  name = Column( String( 120 ), nullable=False, comment="상품명" )  # 상품명(최대 120자, 필수) 컬럼입니다.
  description = Column( String( 255 ), nullable=False, default="", comment="상품 설명" )  # 상품 설명(기본값 빈 문자열) 컬럼입니다.
  image_url = Column( String( 255 ), nullable=True, comment="상품 대표 이미지 경로 또는 URL" )  # 상품 이미지 컬럼입니다.
  price = Column( Integer, nullable=False, comment="현재 판매가(원)" )  # 현재 판매가(정수 원 단위, 필수) 컬럼입니다.
  original_price = Column( Integer, nullable=True, comment="할인 전 정가(원)" )  # 할인 전 정가(선택 값) 컬럼입니다.
  discount_rate = Column( Integer, nullable=True, comment="할인율(%)" )  # 할인율(선택 값) 컬럼입니다.
  badge = Column( String( 30 ), nullable=False, default="NEW", comment="상품 카드 배지 문구" )  # 상단 배지 컬럼입니다.
  hit_count = Column( Integer, nullable=False, default=0, comment="상품 상세 조회(hit) 누적 수" )  # 조회수 컬럼입니다.
  recommend_count = Column( Integer, nullable=False, default=0, comment="회원 추천 누적 수" )  # 추천 수 컬럼입니다.
  is_new = Column( Boolean, nullable=False, default=False, comment="신상품 노출 여부" )  # 신상품 플래그 컬럼입니다.
  is_recommended = Column( Boolean, nullable=False, default=False, comment="추천 상품 큐레이션 노출 여부" )  # 추천 노출 플래그 컬럼입니다.
  card_color = Column( String( 20 ), nullable=False, default="#f1f5f9", comment="상품 썸네일 배경 색상 코드" )  # 배경색 컬럼입니다.
  created_at = Column( DateTime, comment="상품 등록 일시" )  # 등록 일시 컬럼입니다.

  category = relationship( "Category", back_populates="products" )  # Category 모델과 연결하고 반대쪽 속성명을 'products'로 맞춥니다.
  recommendations = relationship(  # 상품별 회원 추천 이력 목록과 연결합니다.
      "ProductRecommendation",
      back_populates="product",
      cascade="all, delete-orphan",  # 상품 삭제 시 관련 추천 이력도 함께 정리합니다.
  )


class ProductRecommendation( Base ):  # 회원별 상품 추천 이력을 관리하는 ORM 모델 클래스입니다.
  __tablename__ = "product_recommendations"  # 실제 DB 테이블 이름을 지정합니다.
  __table_args__ = (  # 동일 회원의 동일 상품 중복 추천 방지 제약 및 테이블 코멘트입니다.
      UniqueConstraint( "user_id", "product_id", name="uq_product_recommendation_user_product" ),
      { "comment": "회원별 상품 추천 이력 테이블" },
  )

  id = Column( Integer, primary_key=True, comment="추천 이력 고유 번호(기본 키)" )  # 추천 이력 기본 키 컬럼입니다.
  user_id = Column(  # 추천을 누른 회원 ID 외래 키 컬럼입니다.
      Integer,
      ForeignKey( "users.id", ondelete="CASCADE" ),  # 회원 탈퇴 시 해당 회원의 추천 이력을 함께 삭제합니다.
      nullable=False,
      comment="추천 회원 고유 번호(외래 키)",
  )
  product_id = Column(  # 추천 대상 상품 ID 외래 키 컬럼입니다.
      Integer,
      ForeignKey( "products.id", ondelete="CASCADE" ),  # 상품 삭제 시 해당 상품의 추천 이력을 함께 삭제합니다.
      nullable=False,
      comment="추천 대상 상품 고유 번호(외래 키)",
  )
  created_at = Column( DateTime, comment="추천 등록 일시" )  # 추천 등록 일시 컬럼입니다.

  product = relationship( "Product", back_populates="recommendations" )  # Product 모델과 연결하고 반대쪽 속성명을 'recommendations'로 맞춥니다.