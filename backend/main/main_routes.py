from flask import Blueprint, render_template  # 블루프린트 생성과 HTML 템플릿 렌더링 함수를 불러옵니다.
from backend.main.main_service import MainService  # 메인 화면 비즈니스 로직을 처리하는 서비스 클래스를 불러옵니다.
from backend.product.product_service import ProductService  # 상품 목록 조회 및 포맷팅을 담당하는 서비스 클래스를 불러옵니다.

main_bp = Blueprint("main", __name__)  # "main" 블루프린트 인스턴스를 생성합니다(기능 확장 시 별도 블루프린트 추가 가능).

main_service = MainService()  # 메인 화면 데이터를 조합할 서비스 인스턴스를 생성합니다.
product_service = ProductService()  # 메인 화면 상품 섹션에 넘길 상품 데이터를 가공할 서비스 인스턴스입니다.

#@main_bp.route("/")  # 메인 홈 경로('/')에 대한 GET 라우트를 등록합니다.
#def index():  # 메인 페이지를 렌더링하는 뷰 함수입니다.
#	categories = main_service.get_categories()  # 메인 화면에 표시할 카테고리 목록을 조회합니다.
#	videos = main_service.get_videos()  # 메인 화면에 표시할 영상/룩북 목록을 조회합니다.
#	new_products = main_service.get_new_products()  # 메인 화면에 표시할 신상품 목록을 조회합니다.
#	recommended_products = main_service.get_recommended_products()  # 메인 화면에 표시할 추천 상품 목록을 조회합니다.
#	return render_template(  # index.html 템플릿에 조회한 데이터를 전달해 렌더링합니다.
#		"index.html",  # 렌더링할 메인 템플릿 파일명입니다.
#		categories=categories,  # 카테고리 목록 데이터
#		videos=videos,  # 영상 목록 데이터
#		new_products=new_products,  # 신상품 목록 데이터
#		recommended_products=recommended_products,  # 추천 상품 목록 데이터
#	)

@main_bp.route( "/", methods=["GET"] )  # GET / 메인 홈 화면 라우트를 등록합니다.
def index():  # 메인 화면을 렌더링하는 뷰 함수입니다.
	videos = main_service.get_videos()  # 메인 화면에 표시할 영상/룩북 목록을 조회합니다.
	categories = main_service.get_categories()  # 메인 화면에 표시할 카테고리 목록을 조회합니다.
	products = product_service.get_all_products()  # image_url, hit_count, recommend_count가 포함된 전체 상품 목록을 조회합니다.
	print( "products: ", products )  # 전체 상품 목록을 콘솔에 출력합니다.
	recommended_products = [ p for p in products if p.get( "is_recommended" ) ]  # 추천 상품 큐레이션 대상 목록을 필터링합니다.
	new_products = [ p for p in products if p.get( "is_new" ) ]  # 신상품 노출 대상 목록을 필터링합니다.

	return render_template(  # index.html 템플릿에 상품 데이터를 전달해 렌더링합니다.
		"index.html",
		products=products,
		recommended_products=recommended_products,
		new_products=new_products,
		videos=videos,  # 영상 목록 데이터
		categories=categories,  # 카테고리 목록 데이터
	)