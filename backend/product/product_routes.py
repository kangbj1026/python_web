from flask import Blueprint, render_template  # 블루프린트 생성과 HTML 템플릿 렌더링 함수를 불러옵니다.
from backend.product.product_service import ProductService  # 상품 비즈니스 로직을 처리하는 서비스 클래스를 불러옵니다.

product_bp = Blueprint("product", __name__, url_prefix="/products")  # "/products" 접두사를 가진 상품 블루프린트를 생성합니다.
product_service = ProductService()  # 상품 목록 및 상세 데이터를 조회할 서비스 인스턴스를 생성합니다.


@product_bp.route("/", methods=["GET"])  # GET /products/ 요청을 처리하는 라우트를 등록합니다.
def product_list():  # 전체 상품 목록 화면을 렌더링하는 뷰 함수입니다.
	products = product_service.get_all_products()  # 전체 상품 목록 데이터를 조회합니다.
	return render_template("products.html", products=products)  # products.html 템플릿에 상품 목록을 넘겨 렌더링합니다.


@product_bp.route("/<int:product_id>", methods=["GET"])  # GET /products/<상품ID> 요청을 처리하는 라우트를 등록합니다.
def product_detail(product_id: int):  # 정수형 product_id를 받아 상품 상세 화면을 렌더링하는 뷰 함수입니다.
	product = product_service.get_product_detail(product_id)  # 전달받은 ID에 해당하는 상품 상세 데이터를 조회합니다.
	return render_template("product_detail.html", product=product)  # product_detail.html 템플릿에 상품 정보를 넘겨 렌더링합니다.