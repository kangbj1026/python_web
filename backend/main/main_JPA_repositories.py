from backend.db.session import SessionLocal, serialize_product  # 공용 DB 세션 팩토리와 상품 직렬화 함수를 불러옵니다.
from backend.models import Category, Product, Video  # 중앙 모델 패키지에서 Category, Product, Video 모델을 불러옵니다.


class MainJPARepository:  # 메인 화면('/') 전용 데이터를 조회하는 레포지토리 클래스입니다.

	def __init__(self, session_factory=SessionLocal):  # 세션 팩토리를 주입받거나 기본 공용 SessionLocal을 사용합니다.
		self.SessionLocal = session_factory  # 인스턴스 속성으로 세션 팩토리를 저장합니다.

	def get_categories_with_count(self) -> list[dict]:  # 메인 화면용 카테고리 목록과 카테고리별 상품 수를 조회합니다.
		with self.SessionLocal() as session:  # 세션이 살아 있는 동안 조회와 집계를 모두 마치고 자동으로 닫습니다.
			categories = session.query(Category).order_by(Category.id.asc()).all()  # 카테고리를 ID 오름차순으로 조회합니다.
			result = []  # 카테고리 요약 딕셔너리를 담을 리스트입니다.
			for cat in categories:  # 각 카테고리별 상품 개수를 집계합니다.
				count = session.query(Product).filter(Product.category_id == cat.id).count()  # 해당 카테고리의 상품 수를 계산합니다.
				result.append({  # 템플릿에서 사용하기 쉬운 형태로 구성합니다.
					"id": cat.id,  # 카테고리 ID입니다.
					"name": cat.name,  # 카테고리명입니다.
					"icon": getattr(cat, "icon", "📦"),  # 카테고리 아이콘(없으면 기본 아이콘)입니다.
					"count": count,  # 해당 카테고리의 상품 개수입니다.
				})
			return result  # 세션 종료 전에 완성된 리스트를 반환합니다.

	def get_videos(self) -> list[dict]:  # 메인 화면용 영상/룩북 목록을 조회합니다.
		with self.SessionLocal() as session:  # 세션을 안전하게 열고 닫습니다.
			videos = session.query(Video).order_by(Video.id.asc()).all()  # 영상 목록을 ID 오름차순으로 조회합니다.
			return [  # 템플릿(badge, duration, title, subtitle)에 맞춘 딕셔너리 리스트를 반환합니다.
				{
					"id": v.id,  # 영상 ID입니다.
					"title": v.title,  # 영상 제목입니다.
					"subtitle": getattr(v, "subtitle", ""),  # 영상 부제목입니다.
					"badge": getattr(v, "badge", "LOOKBOOK"),  # 영상 배지입니다.
					"duration": getattr(v, "duration", "01:00"),  # 재생 시간입니다.
				}
				for v in videos  # 조회된 Video 객체를 순회하며 변환합니다.
			]

	def get_new_products(self, limit: int = 4) -> list[dict]:  # 메인 화면 최신 상품 목록을 조회합니다.
		with self.SessionLocal() as session:  # 세션을 안전하게 열고 닫습니다.
			rows = session.query(Product).order_by(Product.id.desc()).limit(limit).all()  # 최신순으로 지정 개수만큼 조회합니다.
			return [serialize_product(row) for row in rows]  # 공용 직렬화 함수로 변환해 반환합니다.

	def get_recommended_products(self, limit: int = 4) -> list[dict]:  # 메인 화면 추천 상품 목록을 조회합니다.
		with self.SessionLocal() as session:  # 세션을 안전하게 열고 닫습니다.
			rows = session.query(Product).order_by(Product.id.asc()).limit(limit).all()  # 기준 순서대로 지정 개수만큼 조회합니다.
			return [serialize_product(row) for row in rows]  # 공용 직렬화 함수로 변환해 반환합니다.