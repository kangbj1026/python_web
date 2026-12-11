from backend.cart.cart_repository import CartRepository  # 장바구니 DB 작업을 담당하는 레포지토리를 불러옵니다.
from backend.db.session import format_price  # 상품 가격을 '10,000원' 형태로 포맷하는 공용 헬퍼를 불러옵니다.


class CartService:  # 장바구니 비즈니스 규칙, 금액 집계, 입력 검증을 담당하는 서비스 계층입니다.
	def __init__( self, repository: CartRepository | None = None ) -> None:  # 테스트나 커스텀 주입을 고려해 레포지토리를 받습니다.
		self.repository = repository or CartRepository()  # 기본 CartRepository 인스턴스를 초기화합니다.

	def get_cart_summary( self, user_id: int ) -> dict:  # 장바구니 항목 목록과 총 수량·총 금액 요약 정보를 반환합니다.
		raw_items = self.repository.get_cart_items( user_id )  # DB에서 조인된 장바구니 항목 목록을 조회합니다.

		items: list[ dict ] = []  # 화면 렌더링용 필드가 보강된 장바구니 항목 리스트입니다.
		total_quantity = 0  # 장바구니에 담긴 전체 상품 수량 합계입니다.
		total_amount = 0  # 장바구니 전체 금액 합계(원)입니다.

		for row in raw_items:  # 각 항목의 단가·수량·소계를 집계하고 표시용 포맷을 붙입니다.
			unit_price = int( row.get( "unit_price", 0 ) or 0 )  # 항목 단가입니다.
			quantity = max( 1, int( row.get( "quantity", 1 ) or 1 ) )  # 항목 수량입니다.
			subtotal = unit_price * quantity  # 항목별 소계 금액입니다.

			total_quantity += quantity  # 전체 수량에 합산합니다.
			total_amount += subtotal  # 전체 금액에 합산합니다.

			items.append( {  # 템플릿에서 쓰기 쉬운 형태로 딕셔너리를 구성합니다.
				**row,
				"unit_price": unit_price,
				"quantity": quantity,
				"subtotal": subtotal,
				"unit_price_text": format_price( unit_price ) or "0원",
				"subtotal_text": format_price( subtotal ) or "0원",
			} )

		return {  # 장바구니 페이지 및 헤더 배지 등에서 사용할 요약 구조를 반환합니다.
			"items": items,
			"item_count": len( items ),
			"total_quantity": total_quantity,
			"total_amount": total_amount,
			"total_amount_text": format_price( total_amount ) or "0원",
			"is_empty": len( items ) == 0,
		}

	def add_to_cart( self, user_id: int, product_id: int, quantity: int = 1 ) -> dict:  # 장바구니에 상품을 담고 갱신된 요약을 반환합니다.
		pid = int( product_id )  # 상품 ID를 정수로 변환합니다.
		qty = int( quantity )  # 요청 수량을 정수로 변환합니다.
		if pid <= 0:  # 유효하지 않은 상품 ID는 차단합니다.
			raise ValueError( "올바른 상품 ID가 아닙니다." )
		if qty <= 0:  # 1 미만 수량 담기는 방지합니다.
			raise ValueError( "담을 수량은 1개 이상이어야 합니다." )

		self.repository.add_item( user_id=user_id, product_id=pid, quantity=qty )  # 레포지토리를 통해 상품을 담거나 수량을 누적합니다.
		return self.get_cart_summary( user_id )  # 갱신된 장바구니 요약 정보를 반환합니다.

	def update_item_quantity( self, user_id: int, item_id: int, quantity: int ) -> dict:  # 장바구니 항목 수량을 변경하고 갱신된 요약을 반환합니다.
		iid = int( item_id )  # 장바구니 항목 ID를 정수로 변환합니다.
		qty = int( quantity )  # 변경할 수량을 정수로 변환합니다.
		if iid <= 0:  # 유효하지 않은 항목 ID는 차단합니다.
			raise ValueError( "올바른 장바구니 항목 ID가 아닙니다." )

		updated = self.repository.update_quantity( user_id=user_id, item_id=iid, quantity=qty )  # 0 이하면 삭제, 1 이상이면 수량 변경을 수행합니다.
		if not updated:  # 대상 항목이 없거나 본인 소유가 아닌 경우 예외를 발생시킵니다.
			raise LookupError( "장바구니 항목을 찾을 수 없습니다." )

		return self.get_cart_summary( user_id )  # 갱신된 장바구니 요약 정보를 반환합니다.

	def remove_item( self, user_id: int, item_id: int ) -> dict:  # 장바구니에서 특정 항목을 삭제하고 갱신된 요약을 반환합니다.
		iid = int( item_id )  # 장바구니 항목 ID를 정수로 변환합니다.
		if iid <= 0:  # 유효하지 않은 항목 ID는 차단합니다.
			raise ValueError( "올바른 장바구니 항목 ID가 아닙니다." )

		deleted = self.repository.remove_item( user_id=user_id, item_id=iid )  # 항목 삭제를 실행합니다.
		if not deleted:  # 삭제할 항목이 없으면 예외를 발생시킵니다.
			raise LookupError( "삭제할 장바구니 항목을 찾을 수 없습니다." )

		return self.get_cart_summary( user_id )  # 갱신된 장바구니 요약 정보를 반환합니다.

	def clear_cart( self, user_id: int ) -> dict:  # 장바구니를 비우고 비워진 상태의 요약을 반환합니다.
		self.repository.clear_cart( user_id=user_id )  # 회원 장바구니 항목을 일괄 삭제합니다.
		return self.get_cart_summary( user_id )  # 초기화된 장바구니 요약을 반환합니다.	