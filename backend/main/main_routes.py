from backend.main.main_service import MainService  # 메인 화면 비즈니스 로직을 처리하는 서비스 클래스를 불러옵니다.
from flask import Blueprint, render_template  # 블루프린트 생성과 HTML 템플릿 렌더링 함수를 불러옵니다.

main_bp = Blueprint("main", __name__)  # "main" 블루프린트 인스턴스를 생성합니다(기능 확장 시 별도 블루프린트 추가 가능).

main_service = MainService()  # 메인 화면 데이터를 조합할 서비스 인스턴스를 생성합니다.


@main_bp.route("/")  # 메인 홈 경로('/')에 대한 GET 라우트를 등록합니다.
def index():  # 메인 페이지를 렌더링하는 뷰 함수입니다.
	categories = main_service.get_categories()  # 메인 화면에 표시할 카테고리 목록을 조회합니다.
	videos = main_service.get_videos()  # 메인 화면에 표시할 영상/룩북 목록을 조회합니다.
	new_products = main_service.get_new_products()  # 메인 화면에 표시할 신상품 목록을 조회합니다.
	recommended_products = main_service.get_recommended_products()  # 메인 화면에 표시할 추천 상품 목록을 조회합니다.
	return render_template(  # index.html 템플릿에 조회한 데이터를 전달해 렌더링합니다.
		"index.html",  # 렌더링할 메인 템플릿 파일명입니다.
		categories=categories,  # 카테고리 목록 데이터
		videos=videos,  # 영상 목록 데이터
		new_products=new_products,  # 신상품 목록 데이터
		recommended_products=recommended_products,  # 추천 상품 목록 데이터
	)