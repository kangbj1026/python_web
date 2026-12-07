from flask import (  # Flask 라우팅, 폼 입력, 세션 관리, 템플릿 렌더링 및 리다이렉트 함수를 불러옵니다.
	Blueprint,
	flash,
	redirect,
	render_template,
	request,
	session,
	url_for,
)

from backend.user.user_service import UserService, UserServiceError, FieldValidationError  # 회원 비즈니스 로직과 커스텀 예외 클래스를 불러옵니다.

user_bp = Blueprint("user", __name__, url_prefix="/users")  # "/users" 경로 접두사를 사용하는 회원 블루프린트를 생성합니다.
user_service = UserService()  # 회원가입, 로그인, 소셜 로그인을 처리할 서비스 인스턴스를 생성합니다.


def get_current_user():  # 현재 세션에 로그인된 회원 객체를 반환하는 헬퍼 함수입니다.
	user_id = session.get("user_id")  # 세션에서 저장된 회원 ID를 꺼냅니다.
	if not user_id:  # 로그인된 세션이 없으면 None을 반환합니다.
		return None
	return user_service.get_user_by_id(int(user_id))  # DB에서 최신 회원 정보를 조회해 반환합니다.


@user_bp.app_context_processor  # 모든 Jinja2 템플릿에서 current_user 변수를 바로 쓸 수 있도록 등록합니다.
def inject_current_user():  # 템플릿 컨텍스트에 현재 로그인 회원 정보를 주입합니다.
	return {"current_user": get_current_user()}  # 헤더 등에서 로그인 상태, role, grade, name 등을 표시할 때 활용합니다.


# 기존 라우트 함수 내부 POST 처리 부분 예시입니다.
@user_bp.route("/register", methods=["GET", "POST"])  # [유지] 기존 라우트 데코레이터 및 함수명
def register():
	if request.method == "POST":
		form_data = request.form.to_dict()  # [유지]
		try:
			user = user_service.register_user(form_data)  # [유지] 기존 가입 호출
			session["user_id"] = user.id  # [유지]
			flash(f"{user.name}님, 회원가입이 완료되었습니다.", "success")  # [유지]
			return redirect(url_for("user.profile"))  # [유지]
		except FieldValidationError as exc:  # [추가] 에러 화면 대신 alert용 메시지와 input name을 템플릿으로 전달
			return render_template(
				"auth/register.html",
				form_data=form_data,
				error_message=exc.message,
				error_field=exc.field,
			), 400

	return render_template(  # [수정] GET 요청 시에도 error_message, error_field 기본값 전달
		"auth/register.html",
		form_data={},
		error_message=None,
		error_field=None,
	)


@user_bp.route("/login", methods=["GET", "POST"])  # GET은 로그인 화면, POST는 로그인 인증 처리를 담당합니다.
def login():  # 이메일과 비밀번호로 로그인하는 뷰 함수입니다.
	if request.method == "POST":  # 로그인 폼 제출(POST) 요청을 처리합니다.
		email = request.form.get("email", "")  # 입력한 이메일을 가져옵니다.
		password = request.form.get("password", "")  # 입력한 비밀번호를 가져옵니다.

		try:  # 인증 및 계정 상태 검증을 시도합니다.
			user = user_service.authenticate(email=email, password=password)
			session["user_id"] = user.id  # 인증 성공 시 세션에 회원 ID를 저장합니다.
			flash(f"{user.name}님, 환영합니다.", "success")  # 로그인 성공 메시지를 등록합니다.
			next_url = request.args.get("next")  # 로그인 전 이동하려던 경로(?next=...)가 있는지 확인합니다.
			if next_url and next_url.startswith("/"):  # 오픈 리다이렉트 방지를 위해 내부 상대 경로만 허용합니다.
				return redirect(next_url)
			return redirect(url_for("user.profile"))  # 기본 이동 경로인 회원 프로필 페이지로 이동합니다.
		except UserServiceError as exc:  # 인증 실패 또는 계정 상태 제한 시 오류 메시지를 표시합니다.
			flash(exc.message, "error")
			return render_template("auth/login.html", email=email), 401

	return render_template("auth/login.html", email="")  # GET 요청 시 로그인 템플릿을 렌더링합니다.


@user_bp.route("/logout", methods=["POST"])  # 로그아웃은 상태 변경 작업이므로 POST 요청으로 처리합니다.
def logout():  # 현재 세션을 초기화해 로그아웃하는 뷰 함수입니다.
	session.pop("user_id", None)  # 세션에서 user_id를 제거합니다.
	flash("로그아웃되었습니다.", "info")  # 로그아웃 완료 안내 메시지를 등록합니다.
	return redirect(url_for("user.login"))  # 로그인 페이지로 이동합니다.


@user_bp.route("/profile", methods=["GET", "POST"])  # [수정] GET 조회 및 POST 내정보 수정 지원
def profile():
	current_user = get_current_user()
	if not current_user:
		flash("로그인이 필요한 페이지입니다.", "warning")
		return redirect(url_for("user.login", next=request.path))

	if request.method == "POST":  # [추가] 내정보 수정 처리
		form_data = request.form.to_dict()
		try:
			updated_user = user_service.update_profile(current_user.id, form_data)
			flash("회원 정보가 수정되었습니다.", "success")
			return redirect(url_for("user.profile"))
		except FieldValidationError as exc:
			return render_template(
				"auth/profile.html",
				user=current_user,
				form_data=form_data,
				error_message=exc.message,
				error_field=exc.field,
			), 400

	return render_template(  # [수정] GET 요청 시에도 에러/폼 데이터 기본값 전달
		"auth/profile.html",
		user=current_user,
		form_data={},
		error_message=None,
		error_field=None,
	)

@user_bp.route("/social/<provider>", methods=["GET"])  # 소셜 로그인(google, kakao, naver) 시작 진입점입니다.
def social_login(provider: str):  # 실제 OAuth 인가 URL 리다이렉트 또는 테스트 콜백으로 연결하는 뷰 함수입니다.
	normalized_provider = provider.strip().lower()  # URL 경로의 제공자명을 소문자로 통일합니다.
	if normalized_provider not in {"google", "kakao", "naver"}:  # 지원하지 않는 소셜 제공자 요청 차단
		flash("지원하지 않는 소셜 로그인입니다.", "error")
		return redirect(url_for("user.login"))

	# 실제 OAuth 연동 전 단계에서도 화면/플로우를 테스트할 수 있도록 콜백 라우트와 안내 템플릿을 연결합니다.
	return render_template(
		"auth/social_connect.html",
		provider=normalized_provider.upper(),
	)


@user_bp.route("/social/<provider>/callback", methods=["GET", "POST"])  # 소셜 인증 완료 후 회원 로그인/가입을 처리하는 콜백 라우트입니다.
def social_callback(provider: str):  # 소셜 제공자에서 받은 식별 정보로 로그인 또는 자동 가입을 수행합니다.
	provider_user_id = (  # POST 폼 또는 GET 쿼리에서 소셜 고유 식별자를 가져옵니다.
		request.form.get("provider_user_id")
		or request.args.get("provider_user_id")
		or ""
	)
	email = request.form.get("email") or request.args.get("email")  # 소셜 제공 이메일(선택)을 가져옵니다.
	name = request.form.get("name") or request.args.get("name")  # 소셜 제공 이름/닉네임(선택)을 가져옵니다.
	role = request.form.get("role") or request.args.get("role") or "BUYER"  # 신규 소셜 가입 시 기본 역할(BUYER/SELLER)을 가져옵니다.

	try:  # 소셜 계정 조회, 기존 이메일 계정 연동 또는 신규 가입을 처리합니다.
		user = user_service.login_or_register_social(
			provider=provider,
			provider_user_id=provider_user_id,
			email=email,
			name=name,
			role=role,
		)
		session["user_id"] = user.id  # 로그인된 회원 ID를 세션에 저장합니다.
		flash(f"{provider.upper()} 계정으로 로그인되었습니다.", "success")  # 소셜 로그인 완료 메시지를 등록합니다.
		return redirect(url_for("user.profile"))  # 프로필 페이지로 리다이렉트합니다.
	except UserServiceError as exc:  # 소셜 인증/연동 오류 발생 시 로그인 화면으로 안내합니다.
		flash(exc.message, "error")
		return redirect(url_for("user.login"))