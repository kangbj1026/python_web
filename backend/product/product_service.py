from backend.product.product_repository import ProductRepository  # 상품 DB 조회 및 상태 변경을 담당하는 레포지토리를 불러옵니다.


class ProductService:  # 상품 목록 및 상세 화면용 데이터를 가공하는 서비스 클래스입니다.

	def __init__( self, repository: ProductRepository | None = None ):  # 레포지토리를 주입받거나 기본 인스턴스를 생성합니다.
		self.repository = repository or ProductRepository()  # 인스턴스 속성으로 레포지토리를 저장합니다.

	def get_all_products( self ) -> list[dict]:  # 전체 상품 목록을 화면용 형태로 가공해 반환합니다.
		raw_products = self.repository.get_all_products() or []  # 레포지토리에서 전체 상품 목록을 조회합니다.
		return [ self._format_product( p ) for p in raw_products ]  # 각 상품 데이터를 화면 출력용으로 가공해 반환합니다.

	def get_product_detail( self, product_id: int ) -> dict | None:  # 조회수를 늘리지 않고 단건 상품 상세 데이터를 조회·가공해 반환합니다.
		product = self.repository.get_product_by_id( product_id )  # 상품 ID로 단건 상품 데이터를 조회합니다.
		if not product:  # 해당 상품이 없으면 None을 반환합니다.
			return None
		return self._format_product( product )  # 조회된 상품 데이터를 화면 출력용으로 가공해 반환합니다.

	def get_product_detail_with_hit( self, product_id: int, user_id: int | None = None ) -> dict | None:  # 상세 진입 시 hit 수를 1 증가시키고 상세 데이터를 반환합니다.
		product = self.repository.increment_hit( product_id )  # 조회수(hit_count)를 1 증가시킨 상품 데이터를 가져옵니다.
		if not product:  # 해당 상품이 없으면 None을 반환합니다.
			return None

		formatted = self._format_product( product )  # 화면 출력용으로 상품 데이터를 가공합니다.
		if user_id is not None:  # 로그인한 회원인 경우 해당 상품 추천 여부를 함께 조회해 넣습니다.
			formatted["is_recommended_by_user"] = self.repository.has_user_recommended( user_id, product_id )
		else:  # 비로그인 상태는 False로 기본 설정합니다.
			formatted["is_recommended_by_user"] = False
		return formatted  # 가공된 상세 데이터를 반환합니다.

	def toggle_product_recommendation( self, user_id: int, product_id: int ) -> dict | None:  # 회원의 상품 추천 상태를 토글하고 갱신 결과를 반환합니다.
		return self.repository.toggle_recommendation( user_id, product_id )  # 레포지토리의 트랜잭션 토글 처리를 호출합니다.

	def _format_product( self, product: dict ) -> dict:  # 상품 딕셔너리를 화면 표시용으로 정리하는 헬퍼 메서드입니다.
		formatted = dict( product )  # 원본 딕셔너리를 보존하기 위해 복사합니다.

		raw_price = formatted.get( "price" )  # 기존 price 값을 가져옵니다.
		if isinstance( raw_price, ( int, float ) ):  # 숫자 타입인 경우
			formatted["price"] = f"{int( raw_price ):,}원"  # 천 단위 콤마와 '원'을 붙입니다.
		elif isinstance( raw_price, str ):  # 문자열 타입인 경우
			cleaned = raw_price.replace( "원", "" ).replace( ",", "" ).strip()  # 단위와 쉼표를 제거합니다.
			if cleaned.isdigit():  # 순수 숫자 문자열이면 정수로 변환해 포맷팅합니다.
				formatted["price"] = f"{int( cleaned ):,}원"
			else:  # 이미 '10,000원' 형태이거나 일반 문자열이면 그대로 유지합니다.
				formatted["price"] = raw_price.strip()
		elif raw_price is None:  # 값이 없으면 빈 문자열로 처리합니다.
				formatted["price"] = ""

		raw_image = formatted.get( "image_url" )  # 상품 이미지 경로/URL 값을 가져옵니다.
		formatted["image_url"] = raw_image.strip() if isinstance( raw_image, str ) and raw_image.strip() else None  # 공백 제거 후 비어 있으면 None으로 통일합니다.
		formatted["hit_count"] = int( formatted.get( "hit_count" ) or 0 )  # hit_count를 정수형으로 보장합니다.
		formatted["recommend_count"] = int( formatted.get( "recommend_count" ) or 0 )  # recommend_count를 정수형으로 보장합니다.

		return formatted  # 가공된 상품 딕셔너리를 반환합니다.

	def create_product( self, form_data: dict ) -> dict:  # 입력 폼 데이터를 정제해 새 상품을 등록합니다.
		payload = self._normalize_payload( form_data, is_create=True )  # 필수값 검증 및 타입 변환을 수행합니다.
		created = self.repository.create_product( payload )  # 레포지토리를 통해 DB에 상품을 저장합니다.
		return self._format_product( created )  # 화면 출력용 포맷으로 가공해 반환합니다.

	def update_product( self, product_id: int, form_data: dict ) -> dict | None:  # 입력 폼 데이터를 정제해 기존 상품을 수정합니다.
		payload = self._normalize_payload( form_data, is_create=False )  # 수정할 필드 값만 정제합니다.
		updated = self.repository.update_product( product_id, payload )  # 레포지토리를 통해 DB 레코드를 갱신합니다.
		if not updated:  # 대상 상품이 없으면 None을 반환합니다.
			return None
		return self._format_product( updated )  # 화면 출력용 포맷으로 가공해 반환합니다.

	def delete_product( self, product_id: int ) -> bool:  # 상품 ID 기준으로 상품을 삭제합니다.
		return self.repository.delete_product( product_id )  # 레포지토리 삭제 결과를 반환합니다.

	def _normalize_payload( self, form_data: dict, is_create: bool = True ) -> dict:  # 폼 입력값을 모델 타입에 맞게 정제하는 내부 메서드입니다.
		name = str( form_data.get( "name", "" ) ).strip()  # 상품명 앞뒤 공백을 제거합니다.
		if is_create and not name:  # 신규 등록 시 상품명이 비어 있으면 예외를 발생시킵니다.
			raise ValueError( "상품명은 필수 입력 항목입니다." )

		raw_price = str( form_data.get( "price", "" ) ).replace( ",", "" ).replace( "원", "" ).strip()  # 가격 문자열에서 쉼표와 '원'을 제거합니다.
		if not raw_price.isdigit():  # 정수 변환이 불가능한 가격이면 예외를 발생시킵니다.
			raise ValueError( "판매가는 숫자로 입력해 주세요." )
		price = int( raw_price )  # 정수로 변환합니다.

		raw_original = str( form_data.get( "original_price", "" ) ).replace( ",", "" ).replace( "원", "" ).strip()  # 정가 입력값을 정제합니다.
		original_price = int( raw_original ) if raw_original.isdigit() else None  # 숫자가 아니면 None으로 처리합니다.

		raw_discount = str( form_data.get( "discount_rate", "" ) ).replace( "%", "" ).strip()  # 할인율 입력값을 정제합니다.
		discount_rate = int( raw_discount ) if raw_discount.isdigit() else None  # 숫자가 아니면 None으로 처리합니다.

		raw_category = str( form_data.get( "category_id", "" ) ).strip()  # 카테고리 ID 입력값을 정제합니다.
		category_id = int( raw_category ) if raw_category.isdigit() else None  # 숫자가 아니면 None으로 처리합니다.

		raw_image = str( form_data.get( "image_url", "" ) ).strip()  # 이미지 경로/URL 앞뒤 공백을 제거합니다.
		image_url = raw_image if raw_image else None  # 비어 있으면 None으로 저장합니다.

		badge = str( form_data.get( "badge", "" ) ).strip() or "NEW"  # 배지 값이 없으면 기본값 'NEW'를 사용합니다.
		description = str( form_data.get( "description", "" ) ).strip()  # 상품 설명 문자열을 가져옵니다.
		card_color = str( form_data.get( "card_color", "" ) ).strip() or "#f1f5f9"  # 썸네일 배경색 기본값을 지정합니다.

		is_new = str( form_data.get( "is_new", "" ) ).strip().lower() in { "1", "true", "on", "yes" }  # 신상품 노출 체크박스 값을 불리언으로 변환합니다.
		is_recommended = str( form_data.get( "is_recommended", "" ) ).strip().lower() in { "1", "true", "on", "yes" }  # 추천 상품 노출 체크박스 값을 불리언으로 변환합니다.

		payload = {  # 정제된 컬럼 값 딕셔너리를 구성합니다.
			"category_id": category_id,
			"description": description,
			"image_url": image_url,
			"price": price,
			"original_price": original_price,
			"discount_rate": discount_rate,
			"badge": badge,
			"card_color": card_color,
			"is_new": is_new,
        	"is_recommended": is_recommended,
		}
		if name:  # 상품명이 있을 때만 payload에 포함합니다.
			payload["name"] = name
		return payload  # 정제된 딕셔너리를 반환합니다.

	