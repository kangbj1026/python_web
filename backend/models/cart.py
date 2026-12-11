from datetime import datetime  # 생성/수정 시각 기록을 위해 datetime을 불러옵니다.
from sqlalchemy import Column, DateTime, ForeignKey, Integer, UniqueConstraint  # SQLAlchemy 컬럼 및 제약 조건 타입을 불러옵니다.
from sqlalchemy.orm import relationship  # 모델 간 ORM 관계 설정을 위해 relationship을 불러옵니다.
from backend.db.session import Base  # 프로젝트 공통 Declarative Base를 불러옵니다.


class Cart( Base ):  # 회원별 장바구니 헤더를 나타내는 ORM 모델입니다.
	__tablename__ = "carts"  # DB 테이블명을 carts로 지정합니다.

	id = Column( Integer, primary_key=True, autoincrement=True )  # 장바구니 기본키입니다.
	user_id = Column( Integer, ForeignKey( "users.id", ondelete="CASCADE" ), nullable=False, unique=True, index=True )  # 회원당 1개의 장바구니를 갖도록 유니크 제약과 인덱스를 둡니다.
	created_at = Column( DateTime, default=datetime.utcnow, nullable=False )  # 장바구니 최초 생성 시각입니다.
	updated_at = Column( DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False )  # 장바구니 마지막 변경 시각입니다.


	items = relationship(  # 장바구니에 담긴 상품 항목 목록입니다.
		"CartItem",
		back_populates="cart",
		cascade="all, delete-orphan",
		passive_deletes=True,
	)


class CartItem( Base ):  # 장바구니에 담긴 개별 상품 및 수량을 나타내는 ORM 모델입니다.
	__tablename__ = "cart_items"  # DB 테이블명을 cart_items로 지정합니다.
	__table_args__ = (  # 같은 장바구니에 동일 상품이 중복 행으로 쌓이지 않도록 유니크 제약을 겁니다.
		UniqueConstraint( "cart_id", "product_id", name="uq_cart_item_cart_product" ),
	)

	id = Column( Integer, primary_key=True, autoincrement=True )  # 장바구니 항목 기본키입니다.
	cart_id = Column( Integer, ForeignKey( "carts.id", ondelete="CASCADE" ), nullable=False, index=True )  # 소속 장바구니 ID입니다.
	product_id = Column( Integer, ForeignKey( "products.id", ondelete="CASCADE" ), nullable=False, index=True )  # 담은 상품 ID입니다.
	quantity = Column( Integer, nullable=False, default=1 )  # 담은 수량(1 이상)입니다.
	created_at = Column( DateTime, default=datetime.utcnow, nullable=False )  # 항목 추가 시각입니다.
	updated_at = Column( DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False )  # 수량 변경 시각입니다.

	cart = relationship( "Cart", back_populates="items" )  # 상위 Cart 객체와 연결합니다.
	product = relationship( "Product" )  # 상품 상세 정보(상품명, 가격, 이미지 등) 조회를 위한 관계입니다.