from backend.config import Config  # 환경 변수 설정 클래스 불러오기
from flask import Flask  # Flask 웹 프레임워크 클래스 불러오기
from backend.main.main_routes import main_bp  # 우리가 만든 메인 라우트 블루프린트 불러오기
from backend.memo.memo_routes import memo_bp
from backend.category.category_routes import category_bp
from backend.product.product_routes import product_bp
from backend.user.user_routes import user_bp  # 회원 관련 라우트 블루프린트 불러오기
from backend.cart.cart_routes import cart_bp  # 장바구니 관련 라우트 블루프린트 불러오기
from backend.db.session import Base, engine  # 공통 Base와 DB 엔진을 불러옵니다.
from flask import session  # 로그인 회원 ID 확인을 위해 session을 불러옵니다.
from backend.cart.cart_service import CartService  # 장바구니 수량 조회를 위해 CartService를 불러옵니다.

_nav_cart_service = CartService()  # 네비게이션 카운트 조회용 서비스 인스턴스입니다.

def init_db() -> None:  # 없는 테이블만 안전하게 생성하는 초기화 함수입니다.
	Base.metadata.create_all( bind=engine )  # 이미 존재하는 테이블은 건너뛰고 새 테이블만 생성합니다.

@cart_bp.app_context_processor  # 모든 템플릿에서 공통으로 참조할 변수를 주입합니다.
def inject_cart_badge():  # 현재 로그인 회원의 장바구니 총 수량을 내려줍니다.
  raw_user_id = session.get( "user_id" )  # 세션에서 user_id를 조회합니다.
  if raw_user_id is None:  # 비로그인 상태면 0으로 처리합니다.
    return { "cart_total_quantity": 0 }
  try:
    user_id = int( raw_user_id )  # 정수형 회원 ID로 변환합니다.
    if user_id <= 0:
      return { "cart_total_quantity": 0 }
    summary = _nav_cart_service.get_cart_summary( user_id )  # 장바구니 요약 정보를 가져옵니다.
    return { "cart_total_quantity": int( summary.get( "total_quantity", 0 ) or 0 ) }
  except Exception:  # DB 초기화 전이나 예외 상황에서도 헤더 렌더링이 깨지지 않도록 방어합니다.
    return { "cart_total_quantity": 0 }
  
def create_app():
	"""
		Flask 애플리케이션 인스턴스를 생성하고 설정과 라우트를 조립하는 함수.
		(Java의 Spring Boot 설정 및 빈 등록/조립 과정과 비슷한 역할)
		"""
	# Flask 앱 객체 생성
	app = Flask(
		__name__,
		template_folder="../frontend/templates",  # backend 폴더 기준 상위 이동 후 templates 지정
		static_folder="../frontend/static",  # backend 폴더 기준 상위 이동 후 static 지정
	)

	# Config 클래스에 정의된 설정값(DATABASE_URL, SECRET_KEY 등)을 Flask 설정에 반영
	app.config.from_object(Config)

	# main_bp 블루프린트를 앱에 등록 (/, /db-test 같은 경로를 활성화)
	app.register_blueprint(main_bp)
	app.register_blueprint(memo_bp)  # /memos 경로 접두사 붙여서 memo_bp 등록
	app.register_blueprint(category_bp)
	app.register_blueprint(product_bp)
	app.register_blueprint(user_bp)  # /users 경로 접두사 붙여서 user_bp 등록
	app.register_blueprint(cart_bp)  # /carts 경로 접두사 붙여서 cart_bp 등록

  # 조립이 끝난 앱 객체 반환
	return app


# create_app()을 호출해 실제 실행할 앱 인스턴스 생성
app = create_app()

if __name__ == "__main__":
	# python app.py로 직접 실행할 때 개발 서버 시작 (debug=True: 저장 시 자동 재시작)
	app.run(debug=True)