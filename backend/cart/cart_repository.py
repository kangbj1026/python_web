from sqlalchemy.orm import Session, sessionmaker  # SQLAlchemy 세션 및 세션 팩토리 타입을 불러옵니다.
from backend.db.session import SessionLocal as DefaultSessionLocal  # 기본 DB 세션 팩토리를 불러옵니다.
from backend.models.cart import Cart, CartItem  # 장바구니 및 장바구니 항목 ORM 모델을 불러옵니다.
from backend.models.product import Product  # 상품 존재 여부 및 가격/정보 조회를 위해 Product 모델을 불러옵니다.


class CartRepository:  # 장바구니 및 장바구니 항목의 DB CRUD를 담당하는 레포지토리 클래스입니다.
	def __init__( self, session_factory: sessionmaker = DefaultSessionLocal ) -> None:  # 세션 팩토리를 주입받습니다.
		self.SessionLocal = session_factory  # 레포지토리 내부에서 사용할 세션 팩토리를 저장합니다.

	def _get_or_create_cart( self, session: Session, user_id: int ) -> Cart:  # 현재 세션 기준으로 회원 장바구니를 조회하거나 없으면 생성합니다.
		cart = session.query( Cart ).filter( Cart.user_id == user_id ).first()  # 회원 ID로 기존 장바구니를 찾습니다.
		if cart is None:  # 아직 장바구니가 없는 회원이라면 새로 만듭니다.
			cart = Cart( user_id=user_id )  # 회원 ID를 연결한 새 장바구니 객체를 생성합니다.
		session.add( cart )  # 세션에 장바구니를 추가합니다.
		session.flush()  # cart.id를 미리 확보해 CartItem 생성 시 참조할 수 있게 합니다.
		return cart  # 조회 또는 생성된 Cart 객체를 반환합니다.

	def get_cart_items( self, user_id: int ) -> list[ dict ]:  # 회원의 장바구니 항목과 연결된 상품 정보를 딕셔너리 리스트로 반환합니다.
		with self.SessionLocal() as session:  # DB 세션을 엽니다.
			cart = session.query( Cart ).filter( Cart.user_id == user_id ).first()  # 회원의 장바구니를 조회합니다.
		if cart is None:  # 장바구니 자체가 없으면 빈 리스트를 반환합니다.
			return []

		rows = (  # 장바구니 항목과 상품 정보를 함께 조회합니다.
			session.query( CartItem, Product )
			.join( Product, CartItem.product_id == Product.id )
			.filter( CartItem.cart_id == cart.id )
			.order_by( CartItem.id.asc() )
			.all()
		)

		items: list[ dict ] = []  # 서비스 계층으로 넘길 항목 목록을 구성합니다.
		for item, product in rows:  # 각 장바구니 항목과 상품 레코드를 묶어 가공합니다.
			unit_price = int( product.price or 0 )  # 상품 단가를 정수로 가져옵니다.
			qty = int( item.quantity or 1 )  # 담은 수량을 정수로 가져옵니다.
			items.append( {  # 항목별 핵심 데이터를 딕셔너리로 담습니다.
				"item_id": item.id,
				"product_id": product.id,
				"name": product.name,
				"image_url": getattr( product, "image_url", None ),
				"unit_price": unit_price,
				"quantity": qty,
				"subtotal": unit_price * qty,
				"badge": getattr( product, "badge", None ),
				"color": getattr( product, "card_color", "#f3f4f6" ),
			} )
		return items  # 구성된 장바구니 항목 리스트를 반환합니다.

	def add_item( self, user_id: int, product_id: int, quantity: int = 1 ) -> dict:  # 장바구니에 상품을 담고 갱신된 항목 정보를 반환합니다.
		add_qty = max( 1, int( quantity ) )  # 담을 수량은 최소 1 이상으로 보정합니다.
		with self.SessionLocal() as session:  # 트랜잭션 세션을 엽니다.
			product = session.get( Product, product_id )  # 대상 상품이 실제로 존재하는지 확인합니다.
		if product is None:  # 존재하지 않는 상품이면 ValueError를 발생시킵니다.
			raise ValueError( "존재하지 않는 상품입니다." )

		cart = self._get_or_create_cart( session, user_id )  # 회원의 장바구니를 가져오거나 생성합니다.
		item = (  # 반드시 cart_id와 product_id가 '둘 다' 일치하는 항목만 찾아야 합니다.
				session.query( CartItem )
				.filter( CartItem.cart_id == cart.id, CartItem.product_id == product_id )
				.first()
			)

		if item:  # 같은 상품이 이미 있을 때만 수량을 더합니다.
			item.quantity = int( item.quantity or 0 ) + add_qty
		else:  # 다른 상품이면 새 행을 추가합니다.
			item = CartItem( cart_id=cart.id, product_id=product_id, quantity=add_qty )
			session.add( item )
			
		session.flush()  # item.id를 확정합니다.
		item_id = item.id  # 커밋 전 식별자를 확보합니다.
		final_qty = int( item.quantity )  # 커밋 전 최종 수량을 확보합니다.
		session.commit()  # 변경 사항을 DB에 커밋합니다.

		db_items = (
			session.query( CartItem )
			.join( Cart, CartItem.cart_id == Cart.id )
			.filter( Cart.user_id == user_id )
			.all()
		)
		return {  # 담기 처리 결과를 반환합니다.
			"item_id": item_id,
			"product_id": product_id,
			"quantity": final_qty,
		}

	def update_quantity( self, user_id: int, item_id: int, quantity: int ) -> bool:  # 특정 장바구니 항목의 수량을 변경하거나 0 이하면 삭제합니다.
		new_qty = int( quantity )  # 요청 수량을 정수로 변환합니다.
		with self.SessionLocal() as session:  # 트랜잭션 세션을 엽니다.
			cart = session.query( Cart ).filter( Cart.user_id == user_id ).first()  # 본인 소유 장바구니인지 확인하기 위해 조회합니다.
		if cart is None:  # 장바구니가 없으면 False를 반환합니다.
			return False

		item = (  # 해당 장바구니에 속한 항목만 조회합니다.
			session.query( CartItem )
			.filter( CartItem.id == item_id, CartItem.cart_id == cart.id )
			.first()
		)
		if item is None:  # 대상 항목이 없으면 False를 반환합니다.
			return False

		if new_qty <= 0:  # 수량이 0 이하로 지정되면 항목을 삭제합니다.
			session.delete( item )
		else:  # 1 이상이면 새 수량으로 갱신합니다.
			item.quantity = new_qty

		session.commit()  # 변경 사항을 커밋합니다.
		return True  # 정상 처리됨을 반환합니다.

	def remove_item( self, user_id: int, item_id: int ) -> bool:  # 특정 장바구니 항목을 삭제합니다.
		with self.SessionLocal() as session:  # 트랜잭션 세션을 엽니다.
			cart = session.query( Cart ).filter( Cart.user_id == user_id ).first()  # 본인 장바구니를 확인합니다.
		if cart is None:  # 장바구니가 없으면 False를 반환합니다.
			return False

		item = (  # 본인 장바구니 안의 항목만 삭제 대상으로 조회합니다.
			session.query( CartItem )
			.filter( CartItem.id == item_id, CartItem.cart_id == cart.id )
			.first()
		)
		if item is None:  # 항목이 없으면 False를 반환합니다.
			return False

		session.delete( item )  # 장바구니 항목을 삭제합니다.
		session.commit()  # 변경 사항을 커밋합니다.
		return True  # 삭제 성공을 반환합니다.

	def clear_cart( self, user_id: int ) -> None:  # 회원의 장바구니에 담긴 모든 항목을 비웁니다.
		with self.SessionLocal() as session:  # 트랜잭션 세션을 엽니다.
			cart = session.query( Cart ).filter( Cart.user_id == user_id ).first()  # 회원의 장바구니를 조회합니다.
		if cart is None:  # 비울 장바구니가 없으면 그대로 종료합니다.
			return

		session.query( CartItem ).filter( CartItem.cart_id == cart.id ).delete()  # 해당 장바구니의 모든 항목을 삭제합니다.
		session.commit()  # 삭제를 커밋합니다.