from flask import Blueprint, flash, redirect, render_template, request, session, url_for  # 블루프린트, 알림 메시지, 리다이렉트, 템플릿 렌더링, 세션 객체를 불러옵니다.
from backend.product.product_service import ProductService  # 상품 비즈니스 로직을 처리하는 서비스 클래스를 불러옵니다.
from backend.db.session import DEFAULT_IMAGE_EXTENSIONS, DEFAULT_MAX_UPLOAD_BYTES, save_uploaded_file  # 공용 파일 업로드 함수를 불러옵니다.

product_bp = Blueprint( "product", __name__, url_prefix="/products" )  # "/products" 접두사를 가진 상품 블루프린트를 생성합니다.
product_service = ProductService()  # 상품 목록, 상세 및 추천 기능을 처리할 서비스 인스턴스를 생성합니다.


@product_bp.route( "/", methods=["GET"] )  # GET /products/ 요청을 처리하는 라우트를 등록합니다.
def product_list():  # 전체 상품 목록 화면을 렌더링하는 뷰 함수입니다.
	products = product_service.get_all_products()  # 전체 상품 목록 데이터를 조회합니다.
	return render_template( "products.html", products=products )  # products.html 템플릿에 상품 목록을 넘겨 렌더링합니다.


@product_bp.route( "/<int:product_id>", methods=["GET"] )  # GET /products/<상품ID> 요청을 처리하는 라우트를 등록합니다.
def product_detail( product_id: int ):  # 정수형 product_id를 받아 상품 상세 화면을 렌더링하는 뷰 함수입니다.
	user_id = session.get( "user_id" )  # 현재 세션에 저장된 로그인 회원 ID를 가져옵니다(비로그인 시 None).
	product = product_service.get_product_detail_with_hit( product_id, user_id=user_id )  # 조회수를 1 증가시키고 상품 상세 데이터를 조회합니다.
	return render_template( "product_detail.html", product=product )  # product_detail.html 템플릿에 상품 정보를 넘겨 렌더링합니다.


@product_bp.route( "/<int:product_id>/recommend", methods=["POST"] )  # POST /products/<상품ID>/recommend 요청을 처리하는 라우트입니다.
def toggle_product_recommend( product_id: int ):  # 로그인 회원의 상품 추천 상태를 토글하는 뷰 함수입니다.
	user_id = session.get( "user_id" )  # 추천을 누른 회원의 세션 ID를 조회합니다.
	if not user_id:  # 로그인하지 않은 상태라면 추천을 막고 안내 메시지를 남깁니다.
		flash( "회원 로그인 후 추천할 수 있습니다." )  # 화면에 표시할 안내 플래시 메시지를 등록합니다.
		return redirect( url_for( "product.product_detail", product_id=product_id ) )  # 해당 상품 상세 페이지로 돌아갑니다.

	result = product_service.toggle_product_recommendation( user_id=user_id, product_id=product_id )  # 추천 상태를 등록 또는 취소합니다.
	if not result:  # 대상 상품이 존재하지 않는 경우 처리합니다.
		flash( "존재하지 않는 상품입니다." )  # 상품 없음 안내 메시지를 등록합니다.
		return redirect( url_for( "product.product_list" ) )  # 전체 상품 목록으로 이동합니다.

	if result.get( "recommended" ):  # 추천이 등록된 경우 안내 메시지를 남깁니다.
		flash( "상품을 추천했습니다." )  # 추천 완료 플래시 메시지를 등록합니다.
	else:  # 기존 추천이 취소된 경우 안내 메시지를 남깁니다.
		flash( "상품 추천을 취소했습니다." )  # 추천 취소 플래시 메시지를 등록합니다.

	return redirect( url_for( "product.product_detail", product_id=product_id ) )  # 갱신된 추천 수가 반영된 상세 페이지로 이동합니다.

@product_bp.route( "/manage", methods=["GET"] )  # GET /products/manage 상품 간단 관리 화면 라우트입니다.
def product_manage():  # 상품 등록·수정·삭제를 테스트할 수 있는 관리 페이지를 렌더링합니다.
	products = product_service.get_all_products()  # 전체 상품 목록을 조회합니다.
	edit_id_raw = request.args.get( "edit_id", "" ).strip()  # 쿼리 파라미터로 전달된 수정 대상 상품 ID를 읽습니다.
	edit_product = None  # 수정 폼에 채울 기존 상품 데이터 변수입니다.
	if edit_id_raw.isdigit():  # 유효한 숫자 ID가 넘어온 경우 해당 상품을 조회합니다.
		edit_product = product_service.get_product_detail( int( edit_id_raw ) )
	return render_template(  # product_manage.html 템플릿에 목록 및 수정 대상 데이터를 전달합니다.
			"product_manage.html",
			products=products,
			edit_product=edit_product,
	)


@product_bp.route( "/create", methods=["POST"] )  # POST /products/create 새 상품 등록 라우트입니다.
def create_product():  # 폼 데이터와 이미지 파일을 받아 신규 상품을 등록합니다.
	try:  # 파일 검증/저장 및 상품 생성 중 발생할 수 있는 예외를 처리합니다.
		form_payload = request.form.to_dict()  # 텍스트 폼 입력값을 딕셔너리로 복사합니다.
		uploaded_file = request.files.get( "image_file" )  # 업로드된 상품 이미지 파일을 가져옵니다.
		saved_image_url = save_uploaded_file(  # 공용 업로드 함수로 이미지 확장자(기본 이미지) 및 500MB 제한을 검증·저장합니다.
				uploaded_file,
				subfolder="images/products",
				allowed_extensions=DEFAULT_IMAGE_EXTENSIONS,
				max_bytes=DEFAULT_MAX_UPLOAD_BYTES,
		)
		if saved_image_url:  # 새 이미지 파일이 저장되었으면 image_url을 저장된 경로로 지정합니다.
			form_payload[ "image_url" ] = saved_image_url

		product_service.create_product( form_payload )  # 정제된 데이터로 신규 상품을 등록합니다.
		flash( "새 상품이 등록되었습니다." )  # 등록 완료 플래시 메시지를 남깁니다.
	except ValueError as exc:  # 확장자 오류, 용량 초과(500MB), 필수값 누락 등의 안내 메시지를 출력합니다.
		flash( str( exc ) )
	return redirect( url_for( "product.product_manage" ) )  # 상품 관리 화면으로 돌아갑니다.


@product_bp.route( "/<int:product_id>/update", methods=["POST"] )  # POST /products/<상품ID>/update 상품 수정 라우트입니다.
def update_product( product_id: int ):  # 기존 상품 정보와 선택적 새 이미지 파일을 반영해 수정합니다.
	try:  # 파일 검증/저장 및 상품 수정 중 발생할 수 있는 예외를 처리합니다.
		form_payload = request.form.to_dict()  # 텍스트 폼 입력값을 딕셔너리로 복사합니다.
		uploaded_file = request.files.get( "image_file" )  # 수정 시 새로 선택한 이미지 파일을 가져옵니다.
		saved_image_url = save_uploaded_file(  # 새 파일이 있으면 확장자/용량 검증 후 static/images/products에 저장합니다.
				uploaded_file,
				subfolder="images/products",
				allowed_extensions=DEFAULT_IMAGE_EXTENSIONS,
				max_bytes=DEFAULT_MAX_UPLOAD_BYTES,
		)
		if saved_image_url:  # 새 이미지가 업로드된 경우에만 image_url을 교체합니다.
			form_payload[ "image_url" ] = saved_image_url

		print( "form_payload: ", form_payload )  # 디버깅용으로 폼 데이터를 콘솔에 출력합니다.
		updated = product_service.update_product( product_id, form_payload )  # 상품 정보를 수정합니다.
		if not updated:  # 대상 상품이 없는 경우 안내 메시지를 남깁니다.
			flash( "수정할 상품을 찾을 수 없습니다." )
		else:  # 수정 성공 메시지를 남깁니다.
			flash( "상품 정보가 수정되었습니다." )
	except ValueError as exc:  # 검증 실패 시 안내 메시지를 남깁니다.
		flash( str( exc ) )
	return redirect( url_for( "product.product_manage" ) )  # 상품 관리 화면으로 돌아갑니다.


@product_bp.route( "/<int:product_id>/delete", methods=["POST"] )  # POST /products/<상품ID>/delete 상품 삭제 라우트입니다.
def delete_product( product_id: int ):  # 대상 상품을 삭제하고 관리 화면으로 돌아갑니다.
	deleted = product_service.delete_product( product_id )  # 레포지토리/서비스를 통해 상품을 삭제합니다.
	if deleted:  # 삭제 성공 시 안내 메시지를 남깁니다.
		flash( "상품이 삭제되었습니다." )
	else:  # 대상 상품이 없는 경우 안내 메시지를 남깁니다.
		flash( "삭제할 상품을 찾을 수 없습니다." )
	return redirect( url_for( "product.product_manage" ) )  # 상품 관리 페이지로 리다이렉트합니다.