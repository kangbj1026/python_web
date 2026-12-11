from flask import Blueprint, flash, current_app, redirect, render_template, request, session, url_for  # Flask 라우팅·세션·플래시 유틸리티를 불러옵니다.
from backend.cart.cart_service import CartService  # 장바구니 비즈니스 로직을 담당하는 서비스 클래스를 불러옵니다.

cart_bp = Blueprint( "cart", __name__, url_prefix="/cart" )  # '/cart' 하위 장바구니 라우트를 묶는 블루프린트입니다.
cart_service = CartService()  # 장바구니 서비스 인스턴스를 생성합니다.


def _get_current_user_id() -> int | None:  # 현재 세션에서 로그인된 회원 ID를 안전하게 꺼냅니다.
	raw_user_id = session.get( "user_id" )  # 세션에 저장된 user_id 값을 조회합니다.
	if raw_user_id is None:  # 로그인 상태가 아니면 None을 반환합니다.
		return None
	try:
		user_id = int( raw_user_id )  # 정수형 회원 ID로 변환합니다.
		return user_id if user_id > 0 else None
	except ( TypeError, ValueError ):
		return None


@cart_bp.route( "/", methods=["GET"] )  # GET /cart 장바구니 조회 화면 라우트입니다.
def cart_view():  # 장바구니 페이지에 항목 목록과 총액을 렌더링합니다.
	user_id = _get_current_user_id()  # 로그인 회원 ID를 확인합니다.
	if user_id is None:  # 비로그인 상태일 때 오류 없이 로그인 화면으로 보냅니다.
		return _redirect_to_login( "장바구니는 로그인 후 이용할 수 있습니다." )

	summary = cart_service.get_cart_summary( user_id )  # 회원의 장바구니 요약 정보를 조회합니다.
	if not isinstance( summary, dict ) or "items" not in summary:  # 예상치 못한 반환값 방어 처리입니다.
		summary = {
			"items": [],
			"item_count": 0,
			"total_quantity": 0,
			"total_amount": 0,
			"total_amount_text": "0원",
			"is_empty": True,
		}
	return render_template( "cart.html", cart=summary )  # 장바구니 템플릿을 렌더링합니다.


@cart_bp.route( "/add", methods=["POST"] )  # POST /cart/add 상품 담기 라우트입니다.
def add_to_cart():  # 상품 ID와 수량을 받아 장바구니에 담고 리다이렉트합니다.
	user_id = _get_current_user_id()  # 로그인 회원 ID를 확인합니다.
	if user_id is None:  # 비로그인 상태에서 담아도 오류 없이 로그인 화면으로 유도합니다.
		return _redirect_to_login( "로그인 후 상품을 장바구니에 담을 수 있습니다." )

	product_id = request.form.get( "product_id", type=int )  # 폼으로 전달된 상품 ID를 읽습니다.
	quantity = request.form.get( "quantity", default=1, type=int )  # 폼으로 전달된 수량(기본 1)을 읽습니다.

	try:
		cart_service.add_to_cart( user_id=user_id, product_id=product_id or 0, quantity=quantity or 1 )  # 장바구니에 담습니다.
		flash( "상품을 장바구니에 담았습니다." )
	except ( ValueError, TypeError ) as exc:
		flash( str( exc ) )

	return redirect( request.referrer or url_for( "cart.cart_view" ) )  # 이전 화면 또는 장바구니 화면으로 이동합니다.


@cart_bp.route( "/items/<int:item_id>/quantity", methods=["POST"] )  # POST /cart/items/<item_id>/quantity 수량 변경 라우트입니다.
def update_item_quantity( item_id: int ):  # 장바구니 항목 수량을 변경하거나 0 이하면 삭제합니다.
	user_id = _get_current_user_id()  # 로그인 회원 ID를 확인합니다.
	if user_id is None:
		flash( "로그인이 필요합니다." )
		return redirect( url_for( "auth.login" ) )

	quantity = request.form.get( "quantity", default=1, type=int )  # 변경할 수량을 읽습니다.
	try:
		cart_service.update_item_quantity( user_id=user_id, item_id=item_id, quantity=quantity or 0 )  # 수량을 갱신합니다.
		flash( "장바구니 수량이 변경되었습니다." )
	except ( ValueError, LookupError ) as exc:
		flash( str( exc ) )

	return redirect( url_for( "cart.cart_view" ) )  # 장바구니 화면으로 돌아갑니다.


@cart_bp.route( "/items/<int:item_id>/delete", methods=["POST"] )  # POST /cart/items/<item_id>/delete 항목 삭제 라우트입니다.
def remove_cart_item( item_id: int ):  # 선택한 장바구니 항목을 삭제합니다.
	user_id = _get_current_user_id()  # 로그인 회원 ID를 확인합니다.
	if user_id is None:
		flash( "로그인이 필요합니다." )
		return redirect( url_for( "auth.login" ) )

	try:
		cart_service.remove_item( user_id=user_id, item_id=item_id )  # 항목을 삭제합니다.
		flash( "장바구니에서 상품을 삭제했습니다." )
	except ( ValueError, LookupError ) as exc:
		flash( str( exc ) )

	return redirect( url_for( "cart.cart_view" ) )  # 장바구니 화면으로 돌아갑니다.


@cart_bp.route( "/clear", methods=["POST"] )  # POST /cart/clear 장바구니 전체 비우기 라우트입니다.
def clear_cart():  # 장바구니를 비웁니다.
	user_id = _get_current_user_id()  # 로그인 회원 ID를 확인합니다.
	if user_id is None:
		flash( "로그인이 필요합니다." )
		return redirect( url_for( "auth.login" ) )

	cart_service.clear_cart( user_id=user_id )  # 장바구니 항목을 모두 비웁니다.
	flash( "장바구니를 비웠습니다." )
	return redirect( url_for( "cart.cart_view" ) )  # 장바구니 화면으로 돌아갑니다.

def _get_current_user_id() -> int | None:  # 현재 세션에서 로그인된 회원 ID를 안전하게 꺼냅니다.
	raw_user_id = session.get( "user_id" )  # 세션에 저장된 user_id 값을 조회합니다.
	if raw_user_id is None:  # 비로그인 상태면 None을 반환합니다.
		return None
	try:
		user_id = int( raw_user_id )  # 정수형 회원 ID로 변환합니다.
		return user_id if user_id > 0 else None
	except ( TypeError, ValueError ):
		return None


def _redirect_to_login( message: str ):  # 실제 로그인 라우트명에 맞춰 안전하게 리다이렉트합니다.
	flash( message )  # 안내 메시지를 플래시로 등록합니다.
	candidates = ( "auth.login", "login", "member.login", "user.login" )  # 프로젝트에서 흔히 쓰는 로그인 엔드포인트 후보입니다.
	for endpoint in candidates:  # 등록된 라우트 중 존재하는 엔드포인트를 찾습니다.
		if endpoint in current_app.view_functions:
			return redirect( url_for( endpoint ) )
	return redirect( "/login" )  # 후보 엔드포인트가 없을 때의 안전한 기본 경로입니다.