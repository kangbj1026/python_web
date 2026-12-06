from flask import Blueprint, render_template, request  # Flask 블루프린트, 템플릿 렌더러, 요청 객체를 불러옵니다.
from backend.category.category_service import CategoryService  # 카테고리 비즈니스 로직을 담당하는 서비스 클래스를 불러옵니다.

category_bp = Blueprint("category", __name__)  # 카테고리 라우트들을 묶을 블루프린트 인스턴스를 생성합니다.
category_service = CategoryService()  # 카테고리 페이지 데이터를 조합할 서비스 인스턴스를 생성합니다.


@category_bp.route("/categories", methods=["GET"])  # GET /categories 요청을 처리하는 라우트를 등록합니다.
def categories():  # 카테고리 화면을 렌더링하는 뷰 함수입니다.
	category_id = request.args.get("category_id", type=int)  # 쿼리 파라미터 category_id를 정수로 꺼냅니다(없으면 None).
	page_data = category_service.get_category_page_data(category_id)  # 선택된 카테고리에 맞는 화면 데이터를 조회합니다.
	return render_template(  # categories.html 템플릿에 조회된 데이터를 넘겨 HTML을 반환합니다.
		"categories.html",  # 렌더링할 템플릿 파일명입니다.
		project_name="STORE Place",  # 상단/공통 영역에 표시할 사이트 이름입니다.
		categories=page_data["categories"],  # 전체 카테고리 목록(상품 수 포함)을 전달합니다.
		selected_category=page_data["selected_category"],  # 현재 선택된 카테고리 정보를 전달합니다.
		products=page_data["products"],  # 필터링된 상품 목록을 전달합니다.
	)