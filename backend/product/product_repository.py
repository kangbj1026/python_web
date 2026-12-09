from datetime import datetime  # 추천 등록 시각 기록용 datetime을 불러옵니다.
from backend.db.session import SessionLocal, serialize_product  # 공용 DB 세션 팩토리와 상품 직렬화 함수를 불러옵니다.
from backend.models import Product, ProductRecommendation  # 중앙 모델 패키지에서 상품 및 추천 이력 모델을 불러옵니다.


class ProductRepository:  # 상품 도메인 전용 DB 조회 및 상태 변경 레포지토리 클래스입니다.

	def __init__( self, session_factory=SessionLocal ):  # 주입받은 세션 팩토리 또는 기본 공용 SessionLocal을 사용합니다.
		self.SessionLocal = session_factory  # 인스턴스 속성으로 세션 팩토리를 저장합니다.

	def get_all_products( self ) -> list[dict]:  # 전체 상품 목록을 최신순으로 조회합니다.
		with self.SessionLocal() as session:  # 주입된 세션 팩토리로 세션을 열고 블록 종료 시 자동으로 닫습니다.
			rows = session.query( Product ).order_by( Product.id.desc() ).all()  # 상품 ID 내림차순(최신순)으로 전체 조회합니다.
		return [ serialize_product( row ) for row in rows ]  # 세션 활성 상태에서 공용 직렬화 함수로 변환해 반환합니다.

	def get_product_by_id( self, product_id: int ) -> dict | None:  # 기본키(ID)로 단건 상품을 조회합니다.
		with self.SessionLocal() as session:  # 예외 발생 시에도 안전하게 세션을 닫습니다.
			row = session.get( Product, product_id )  # 상품 ID 기준으로 단건 레코드를 조회합니다.
		return serialize_product( row ) if row else None  # 존재하면 직렬화하고 없으면 None을 반환합니다.

	def increment_hit( self, product_id: int ) -> dict | None:  # 상품 상세 조회 시 hit_count를 1 증가시키고 최신 상품 정보를 반환합니다.
		with self.SessionLocal() as session:  # 트랜잭션 관리를 위해 세션을 엽니다.
			row = session.get( Product, product_id )  # 대상 상품 레코드를 조회합니다.
		if not row:  # 상품이 존재하지 않으면 None을 반환합니다.
			return None
		if row not in session:  # 세션에 붙어 있지 않은 경우를 대비해 연결 상태를 보장합니다.
			session.add( row )
		current_hits = int( row.hit_count or 0 )  # 기존 hit_count가 None인 경우를 대비해 정수로 변환합니다.
		row.hit_count = current_hits + 1  # 조회수를 1 증가시킵니다.
		session.commit()  # 변경 사항을 DB에 커밋합니다.
		return serialize_product( row )  # 커밋된 최신 컬럼 값을 읽어 직렬화한 딕셔너리를 반환합니다.

	def has_user_recommended( self, user_id: int, product_id: int ) -> bool:  # 특정 회원이 해당 상품을 추천했는지 여부를 확인합니다.
		with self.SessionLocal() as session:  # 조회용 세션을 엽니다.
			exists_row = (  # (user_id, product_id) 조합의 추천 이력을 조회합니다.
			session.query( ProductRecommendation.id )
			.filter(
				ProductRecommendation.user_id == user_id,
				ProductRecommendation.product_id == product_id,
			)
			.first()
		)
		return exists_row is not None  # 추천 이력이 있으면 True, 없으면 False를 반환합니다.

	def toggle_recommendation( self, user_id: int, product_id: int ) -> dict | None:  # 회원 추천을 등록하거나 취소하고 최신 카운트를 반환합니다.
		with self.SessionLocal() as session:  # 추천 이력과 상품 누적 수를 함께 갱신하기 위해 세션을 엽니다.
			product = session.get( Product, product_id )  # 추천 대상 상품을 조회합니다.
		if not product:  # 대상 상품이 없으면 None을 반환합니다.
			return None

		existing = (  # 기존 추천 이력 존재 여부를 조회합니다.
			session.query( ProductRecommendation )
			.filter(
				ProductRecommendation.user_id == user_id,
				ProductRecommendation.product_id == product_id,
			)
			.first()
		)
		current_count = int( product.recommend_count or 0 )  # 현재 추천 누적 수를 정수로 가져옵니다.

		if product not in session:  # 상품 객체가 세션에 연결되어 있는지 확인합니다.
				session.add( product )

		if existing:  # 이미 추천한 상태라면 추천을 취소합니다.
			session.delete( existing )  # 추천 이력 레코드를 삭제합니다.
			product.recommend_count = max( 0, current_count - 1 )  # 추천 수가 음수가 되지 않도록 1 감소시킵니다.
			recommended = False  # 최종 추천 상태를 False(취소됨)로 설정합니다.
		else:  # 아직 추천하지 않은 상태라면 추천을 등록합니다.
			new_rec = ProductRecommendation(  # 새 추천 이력 객체를 생성합니다.
				user_id=user_id,
				product_id=product_id,
				created_at=datetime.utcnow(),
			)
			session.add( new_rec )  # 세션에 추천 이력을 추가합니다.
			product.recommend_count = current_count + 1  # 추천 누적 수를 1 증가시킵니다.
			recommended = True  # 최종 추천 상태를 True(등록됨)로 설정합니다.

		final_count = int( product.recommend_count or 0 )  # 커밋 전 최종 추천 수를 변수에 확보합니다.
		session.commit()  # 이력 변경과 추천 수 갱신을 한 번에 커밋합니다.
		return {  # 라우트/서비스에서 쓰기 쉽도록 결과 딕셔너리를 반환합니다.
			"product_id": product_id,
			"recommended": recommended,
			"recommend_count": final_count,
		}

	def create_product( self, data: dict ) -> dict:  # 새 상품을 DB에 등록하고 직렬화된 상품 정보를 반환합니다.
		with self.SessionLocal() as session:  # 트랜잭션 관리를 위해 DB 세션을 엽니다.
			new_product = Product(  # 전달받은 딕셔너리 값으로 Product ORM 인스턴스를 생성합니다.
			category_id=data.get( "category_id" ),
			name=data["name"],
			description=data.get( "description", "" ),
			image_url=data.get( "image_url" ),
			price=data["price"],
			original_price=data.get( "original_price" ),
			discount_rate=data.get( "discount_rate" ),
			badge=data.get( "badge", "NEW" ),
			hit_count=0,
			recommend_count=0,
			is_new=bool( data.get( "is_new", False ) ),
			is_recommended=bool( data.get( "is_recommended", False ) ),
			card_color=data.get( "card_color", "#f1f5f9" ),
			created_at=datetime.utcnow(),
			)
		session.add( new_product )  # 세션에 새 상품 객체를 등록합니다.
		session.commit()  # DB에 변경 사항을 커밋합니다.
		session.refresh( new_product )  # 자동 생성된 id 등 최신 DB 상태를 반영합니다.
		return serialize_product( new_product )  # 직렬화된 상품 딕셔너리를 반환합니다.

	def update_product( self, product_id: int, data: dict ) -> dict | None:  # 기존 상품 정보를 수정하고 갱신된 데이터를 반환합니다.
		with self.SessionLocal() as session:  # 트랜잭션 처리를 위해 DB 세션을 엽니다.
			product = session.get( Product, product_id )  # 수정할 대상 상품을 기본키로 조회합니다.
		if not product:  # 대상 상품이 없으면 None을 반환합니다.
			return None

		if "category_id" in data:  # category_id 키가 있으면 값을 갱신합니다.
			product.category_id = data["category_id"]
		if "name" in data:  # name 키가 있으면 상품명을 갱신합니다.
			product.name = data["name"]
		if "description" in data:  # description 키가 있으면 상품 설명을 갱신합니다.
			product.description = data["description"]
		if "image_url" in data:  # image_url 키가 있으면 이미지 경로/URL을 갱신합니다.
			product.image_url = data["image_url"]
		if "price" in data:  # price 키가 있으면 판매가를 갱신합니다.
			product.price = data["price"]
		if "original_price" in data:  # original_price 키가 있으면 정가를 갱신합니다.
			product.original_price = data["original_price"]
		if "discount_rate" in data:  # discount_rate 키가 있으면 할인율을 갱신합니다.
			product.discount_rate = data["discount_rate"]
		if "badge" in data:  # badge 키가 있으면 배지 문구를 갱신합니다.
			product.badge = data["badge"]
		if "is_new" in data:  # is_new 키가 있으면 신상품 노출 여부를 갱신합니다.
			product.is_new = bool( data["is_new"] )
		if "is_recommended" in data:  # is_recommended 키가 있으면 추천 상품 노출 여부를 갱신합니다.
			product.is_recommended = bool( data["is_recommended"] )
		if "card_color" in data:  # card_color 키가 있으면 썸네일 배경색을 갱신합니다.
			product.card_color = data["card_color"]

		session.add( product )  # 현재 세션에 객체를 연결합니다.
		session.commit()  # 변경 사항을 DB에 커밋합니다.
		#session.refresh( product )  # 커밋된 최신 상태를 반영합니다.
		#with self.SessionLocal() as check_session:  # 별도 세션으로 실제 DB 저장 결과를 확인합니다.
		#	reloaded = check_session.get( Product, product_id )  # 커밋 후 DB에서 다시 읽어옵니다.
		return serialize_product( product )  # 직렬화된 상품 딕셔너리를 반환합니다.

	def delete_product( self, product_id: int ) -> bool:  # 대상 상품을 DB에서 삭제하고 성공 여부를 반환합니다.
		with self.SessionLocal() as session:  # 삭제 트랜잭션을 위해 DB 세션을 엽니다.
			product = session.get( Product, product_id )  # 삭제할 대상 상품을 조회합니다.
		if not product:  # 상품이 없으면 False를 반환합니다.
			return False
		session.delete( product )  # 상품 레코드(및 cascade 설정된 추천 이력)를 삭제합니다.
		session.commit()  # 삭제 결과를 DB에 커밋합니다.
		return True  # 삭제 성공을 반환합니다.