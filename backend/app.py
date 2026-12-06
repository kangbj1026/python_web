from backend.config import Config  # 환경 변수 설정 클래스 불러오기
from flask import Flask  # Flask 웹 프레임워크 클래스 불러오기
from backend.main.main_routes import main_bp  # 우리가 만든 메인 라우트 블루프린트 불러오기
from backend.memo.memo_routes import memo_bp
from backend.category.category_routes import category_bp
from backend.product.product_routes import product_bp
from backend.user.user_routes import user_bp  # 회원 관련 라우트 블루프린트 불러오기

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


  # 조립이 끝난 앱 객체 반환
	return app


# create_app()을 호출해 실제 실행할 앱 인스턴스 생성
app = create_app()

if __name__ == "__main__":
	# python app.py로 직접 실행할 때 개발 서버 시작 (debug=True: 저장 시 자동 재시작)
	app.run(debug=True)