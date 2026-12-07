import re  # 정규표현식 검사용 모듈입니다.

from werkzeug.security import check_password_hash, generate_password_hash  # 비밀번호 해싱 및 검증 함수를 불러옵니다.
from typing import Any  # 입력 딕셔너리 타입 힌트용입니다.

from backend.models.user import User  # 회원 ORM 모델 타입 힌트를 위해 불러옵니다.
from backend.user.user_repository import UserRepository  # 회원 DB 접근 레포지토리를 불러옵니다.


ALLOWED_ROLES = {"BUYER", "SELLER"}  # 일반 회원가입으로 선택 가능한 역할 집합입니다(ADMIN은 별도 관리).
ALLOWED_GRADES = {"BRONZE", "SILVER", "GOLD", "VIP"}  # 허용되는 회원 등급 집합입니다.
ALLOWED_PROVIDERS = {"GOOGLE", "KAKAO", "NAVER"}  # 지원하는 소셜 로그인 제공자 집합입니다.

# [추가] 어떤 input name이 잘못되었는지(field)와 안내 메시지(message)를 함께 담는 예외 클래스입니다.
class FieldValidationError(Exception):
	def __init__(self, field: str, message: str) -> None:
		super().__init__(message)
		self.field = field  # 잘못된 입력 요소의 input name 값(예: "email", "name", "phone", "store_name")
		self.message = message  # 사용자에게 보여줄 오류 문구

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")  # 이메일 도메인 형식 정규식
PHONE_PATTERN = re.compile(r"^\d{2,3}-\d{3,4}-\d{4}$")  # 000-0000-0000 형식 정규식
NAME_PATTERN = re.compile(r"^[가-힣a-zA-Z]+$") # 한글(완성형 가-힣)과 영문 대소문자(a-zA-Z)만 허용하는 정규식
MAX_NAME_LENGTH = 30

class UserServiceError(Exception):  # 회원 도메인 비즈니스 규칙 위반 시 발생시키는 커스텀 예외입니다.
	def __init__(self, message: str):  # 사용자에게 보여줄 에러 메시지를 저장합니다.
		super().__init__(message)
		self.message = message  # 라우트에서 플래시 메시지나 응답 메시지로 바로 쓰기 쉽게 보관합니다.

class UserService:  # 회원가입, 로그인, 소셜 로그인 및 회원 정보 조회 로직을 담당하는 서비스 클래스입니다.

	def __init__(self, repository: UserRepository | None = None):  # 레포지토리를 주입받거나 기본 UserRepository 인스턴스를 생성합니다.
		self.repository = repository or UserRepository()  # 인스턴스 속성으로 레포지토리를 저장합니다.

	# [추가] 회원가입 입력값을 검증하고, 실패 시 input name(field)을 함께 반환/예외로 전달합니다.
	def validate_register_form(self, data: dict[str, Any]) -> dict[str, Any]:
		role = (data.get("role") or "BUYER").strip().upper()  # input name="role"
		email = (data.get("email") or "").strip().lower()  # input name="email"
		name = (data.get("name") or "").strip()  # input name="name"
		password = data.get("password") or ""  # input name="password"
		password_confirm = data.get("password_confirm") or ""  # input name="password_confirm"
		phone = (data.get("phone") or "").strip()  # input name="phone"
		store_name = (data.get("store_name") or "").strip()  # input name="store_name"
		business_number = (data.get("business_number") or "").strip()  # input name="business_number"
		postal_code = (data.get("postal_code") or "").strip()  # input name="postal_code"
		default_address = (data.get("default_address") or "").strip()  # input name="default_address"
		agreed_terms = bool(data.get("agreed_terms"))  # input name="agreed_terms"
		agreed_privacy = bool(data.get("agreed_privacy"))  # input name="agreed_privacy"

		print(f"Validating registration form: role={role}, email={email}, name={name}, phone={phone}, store_name={store_name}, agreed_terms={agreed_terms}, agreed_privacy={agreed_privacy}")
		if role not in ("BUYER", "SELLER"):
			raise FieldValidationError("role", "올바른 회원 유형을 선택해 주세요.")

		if "@" not in email:
			raise FieldValidationError("email", "이메일 형식이 올바르지 않습니다.")

		local_part, _ = email.split("@", 1)
		if len(local_part) < 3:  # '@' 앞부분 3자 이상
			raise FieldValidationError("email", "이메일 '@' 앞부분은 3자 이상 입력해 주세요.")

		if not EMAIL_PATTERN.match(email):  # 도메인 형식 확인
			raise FieldValidationError("email", "이메일 도메인을 올바르게 선택하거나 입력해 주세요.")

		if self.repository.get_by_email(email):  # 중복 이메일 확인
			raise FieldValidationError("email", "이미 사용 중인 이메일입니다.")

		if not name:
			raise FieldValidationError("name", "이름을 입력해 주세요.")
		
		if len(name) < 2:  # 이름 2자 이상
			raise FieldValidationError("name", "이름은 2자 이상 입력해 주세요.")

		if len(name) > MAX_NAME_LENGTH:  # [추가] 30자 초과 시 필드 검증 예외 발생
			raise FieldValidationError("name", f"이름은 최대 {MAX_NAME_LENGTH}자까지만 입력할 수 있습니다.")

		if not NAME_PATTERN.fullmatch(name):
			raise FieldValidationError("name", "이름은 한글과 영문 대소문자만 입력할 수 있습니다.")

		if len(password) < 8:  # 비밀번호 8자 이상
			raise FieldValidationError("password", "비밀번호는 8자 이상 입력해 주세요.")

		if password != password_confirm:  # 비밀번호 확인 일치
			raise FieldValidationError("password_confirm", "비밀번호와 비밀번호 확인이 일치하지 않습니다.")

		if not phone:  # 연락처 필수
			raise FieldValidationError("phone", "연락처는 필수 입력 항목입니다.")

		if not PHONE_PATTERN.match(phone):  # 연락처 형식
			raise FieldValidationError("phone", "연락처를 000-0000-0000 형식으로 입력해 주세요.")

		if role == "SELLER":  # 판매자 스토어명 필수
			store_name = (data.get("store_name") or "").strip()
			if not store_name:
				raise FieldValidationError("store_name", "스토어명을 입력해 주세요.")

			repo = getattr(self, "user_repository", None) or getattr(self, "repo", None) or UserRepository()
			if repo.exists_by_store_name(store_name):
				raise FieldValidationError("store_name", "이미 등록된 스토어명입니다. 다른 이름을 입력해 주세요.")

		if not business_number:
			raise FieldValidationError("business_number", "사업자등록번호를 입력해 주세요.")

		biz_digits = re.sub(r"\D", "", business_number)
		if len(biz_digits) != 10:
			raise FieldValidationError("business_number", "사업자등록번호 10자리를 정확히 입력해 주세요.")

		if repo.exists_by_business_number(biz_digits):
			raise FieldValidationError("business_number", "이미 등록된 사업자등록번호입니다.")
		
		if not agreed_terms:  # 이용약관 동의 필수
			raise FieldValidationError("agreed_terms", "필수 이용약관에 동의해 주세요.")

		if not agreed_privacy:  # 개인정보 처리방침 동의 필수
			raise FieldValidationError("agreed_privacy", "필수 개인정보 처리방침에 동의해 주세요.")

		return {  # 정제된 값 반환
			"role": role,
			"email": email,
			"name": name,
			"password": password,
			"phone": phone,
			"store_name": store_name or None,
			"business_number": business_number or None,
			"postal_code": postal_code or None,
			"default_address": default_address or None,
			"agreed_terms": agreed_terms,
			"agreed_privacy": agreed_privacy,
		}
	
	# [수정] 기존 register_user 메서드를 아래처럼 맞춰주세요(기존 validate_register_form은 그대로 유지).
	def register_user(self, data: dict[str, Any]):
			cleaned_data = self.validate_register_form(data)  # [유지] 검증 실패 시 FieldValidationError 발생
			password_hash = generate_password_hash(cleaned_data["password"])  # [유지]

			repo = getattr(self, "user_repository", None) or getattr(self, "repo", None) or UserRepository()
			role = (cleaned_data.get("role") or "BUYER").strip().upper()

			# 판매자일 때만 seller_info 구성, 구매자(BUYER)는 None
			seller_info = None
			if role == "SELLER":
				seller_info = {
					"store_name": cleaned_data.get("store_name", ""),
					"business_number": cleaned_data.get("business_number"),
				}

			return repo.create_user(
				email=cleaned_data["email"],
				password_hash=password_hash,
				name=cleaned_data["name"],
				phone=cleaned_data.get("phone"),
				role=role,
				postal_code=cleaned_data.get("postal_code"),
				default_address=cleaned_data.get("default_address"),
				agreed_terms=bool(cleaned_data.get("agreed_terms", True)),
				agreed_privacy=bool(cleaned_data.get("agreed_privacy", True)),
				seller_info=seller_info,
			)

	def authenticate(self, email: str, password: str) -> User:  # 이메일과 비밀번호로 로그인 인증을 수행합니다.
		cleaned_email = (email or "").strip().lower()  # 입력 이메일 정규화
		if not cleaned_email or not password:  # 이메일 또는 비밀번호 누락 확인
			raise UserServiceError("이메일과 비밀번호를 모두 입력해 주세요.")

		user = self.repository.get_by_email(cleaned_email)  # 이메일로 회원 조회
		if not user:  # 가입된 회원이 없는 경우
			raise UserServiceError("이메일 또는 비밀번호가 올바르지 않습니다.")

		if not user.password_hash:  # 비밀번호가 없는 SNS 전용 계정인 경우 안내
			raise UserServiceError("소셜 로그인으로 가입된 계정입니다. 해당 소셜 로그인을 이용해 주세요.")

		if not check_password_hash(user.password_hash, password):  # 저장된 해시와 입력 비밀번호 비교
			raise UserServiceError("이메일 또는 비밀번호가 올바르지 않습니다.")

		self._validate_login_status(user)  # 계정 상태(ACTIVE 여부) 확인
		self.repository.update_last_login(user.id)  # 로그인 성공 시각 갱신
		return user  # 인증된 회원 객체 반환

	def login_or_register_social(  # SNS 로그인 콜백 데이터를 기준으로 기존 회원 로그인 또는 신규 소셜 가입을 처리합니다.
		self,
		*,
		provider: str,  # GOOGLE, KAKAO, NAVER 등 소셜 제공자
		provider_user_id: str,  # 소셜 플랫폼 고유 회원 식별자
		email: str | None = None,  # 소셜 제공 이메일(선택)
		name: str | None = None,  # 소셜 제공 이름/닉네임(선택)
		role: str = "BUYER",  # 신규 소셜 가입 시 기본 역할
	) -> User:
		normalized_provider = (provider or "").strip().upper()  # 제공자 대문자 통일
		cleaned_provider_uid = (provider_user_id or "").strip()  # 외부 고유 ID 공백 제거

		if normalized_provider not in ALLOWED_PROVIDERS:  # 지원 소셜 제공자 여부 검증
			raise UserServiceError("지원하지 않는 소셜 로그인 제공자입니다.")

		if not cleaned_provider_uid:  # 외부 고유 ID 필수 확인
			raise UserServiceError("소셜 계정 식별 정보가 올바르지 않습니다.")

		user = self.repository.get_by_social(normalized_provider, cleaned_provider_uid)  # 기존 소셜 연동 회원 조회
		if user:  # 이미 연동된 계정이 있으면 상태 확인 후 로그인 처리합니다.
			self._validate_login_status(user)
			self.repository.update_last_login(user.id)
			return user

		cleaned_email = (email or "").strip().lower() or None  # 소셜 이메일 정규화
		if cleaned_email:  # 동일 이메일로 가입된 기존 회원이 있는지 확인합니다.
			existing_user = self.repository.get_by_email(cleaned_email)
			if existing_user:  # 기존 회원이 있으면 소셜 계정만 추가로 연동해 로그인시킵니다.
				self._validate_login_status(existing_user)
				self.repository.add_social_account(
					user_id=existing_user.id,
					provider=normalized_provider,
					provider_user_id=cleaned_provider_uid,
					provider_email=cleaned_email,
				)
				self.repository.update_last_login(existing_user.id)
				return existing_user

		# 기존 회원이 없으면 새 회원을 생성하면서 소셜 연동 정보도 함께 저장합니다.
		fallback_email = cleaned_email or f"{normalized_provider.lower()}_{cleaned_provider_uid}@social.local"  # 이메일 미제공 시 대체 식별 이메일 생성
		fallback_name = (name or "").strip() or f"{normalized_provider.title()} 회원"  # 이름 미제공 시 기본 표시명 생성
		normalized_role = (role or "BUYER").strip().upper()
		if normalized_role not in ALLOWED_ROLES:
			normalized_role = "BUYER"

		created_user = self.repository.create_user(
			email=fallback_email,
			password_hash=None,  # 소셜 전용 계정이므로 비밀번호 해시는 None으로 둡니다.
			name=fallback_name,
			role=normalized_role,
			grade="BRONZE",
			status="ACTIVE",
			agreed_terms=True,
			agreed_privacy=True,
			social_info={
				"provider": normalized_provider,
				"provider_user_id": cleaned_provider_uid,
				"provider_email": cleaned_email,
			},
		)
		self.repository.update_last_login(created_user.id)  # 가입 직후 로그인 시각 기록
		return created_user  # 생성 및 로그인 처리된 회원 객체 반환

	def get_user_by_id(self, user_id: int) -> User | None:  # 세션에 저장된 user_id로 현재 로그인 회원 정보를 조회합니다.
		if not user_id:  # user_id가 비어 있으면 None 반환
			return None
		return self.repository.get_by_id(user_id)  # 레포지토리에서 회원 단건 조회

	def _validate_login_status(self, user: User) -> None:  # 로그인 가능한 계정 상태인지 검사하는 내부 헬퍼 메서드입니다.
		if user.status == "SUSPENDED":  # 정지된 계정 차단
			raise UserServiceError("정지된 계정입니다. 고객센터에 문의해 주세요.")
		if user.status == "WITHDRAWN":  # 탈퇴한 계정 차단
			raise UserServiceError("탈퇴 처리된 계정입니다.")
		if user.status == "DORMANT":  # 휴면 계정 안내
			raise UserServiceError("휴면 상태의 계정입니다. 휴면 해제 후 이용해 주세요.")

	# [추가] UserService 클래스 내부에 추가
	def update_profile(self, user_id: int, data: dict[str, Any]) -> User:
		name = (data.get("name") or "").strip()
		if not name:
			raise FieldValidationError("name", "이름을 입력해 주세요.")
		if len(name) > MAX_NAME_LENGTH:
			raise FieldValidationError("name", f"이름은 최대 {MAX_NAME_LENGTH}자까지만 입력할 수 있습니다.")
		if not NAME_PATTERN.fullmatch(name):
			raise FieldValidationError("name", "이름은 한글과 영문 대소문자만 입력할 수 있습니다.")

		repo = getattr(self, "user_repository", None) or getattr(self, "repo", None) or UserRepository()
		store_name = data.get("store_name")
		if store_name is not None:
			cleaned_store = store_name.strip()
			if not cleaned_store:
				raise FieldValidationError("store_name", "스토어명을 입력해 주세요.")
			# 본인 기존 스토어명이 아닌 경우에만 중복 검사
			current_user = repo.get_by_id(user_id)
			current_store = (
				current_user.seller_profile.store_name.strip()
				if current_user and current_user.seller_profile and current_user.seller_profile.store_name
				else ""
			)
			if cleaned_store.lower() != current_store.lower() and repo.exists_by_store_name(cleaned_store):
				raise FieldValidationError("store_name", "이미 등록된 스토어명입니다.")
			store_name = cleaned_store

		updated = repo.update_profile(
			user_id,
			name=name,
			phone=data.get("phone"),
			postal_code=data.get("postal_code"),
			default_address=data.get("default_address"),
			store_name=store_name,
		)
		if not updated:
			raise FieldValidationError("name", "회원 정보를 찾을 수 없습니다.")
		return updated

	# UserService 클래스 내부에 추가
	def update_profile(self, user_id: int, data: dict[str, Any]):  # 로그인된 회원의 기본 정보 및 판매자 스토어명을 검증 후 수정합니다.
		name = (data.get("name") or "").strip()  # 이름 앞뒤 공백을 제거합니다.
		if not name:  # 이름 필수 입력 확인
			raise FieldValidationError("name", "이름을 입력해 주세요.")
		if len(name) > MAX_NAME_LENGTH:  # 이름 최대 30자 제한 확인
			raise FieldValidationError("name", f"이름은 최대 {MAX_NAME_LENGTH}자까지만 입력할 수 있습니다.")
		if not NAME_PATTERN.fullmatch(name):  # 한글(완성형)과 영문 대소문자만 허용
			raise FieldValidationError("name", "이름은 한글과 영문 대소문자만 입력할 수 있습니다.")

		phone = (data.get("phone") or "").strip() or None  # 프론트에서 포맷팅된 연락처 문자열을 공백만 정리해 반영합니다.

		postal_code = re.sub(r"\D", "", (data.get("postal_code") or "").strip())  # 우편번호는 숫자만 추출합니다.
		default_address = (data.get("default_address") or "").strip()  # 기본 배송지 공백을 제거합니다.
		if postal_code and len(postal_code) != 5:  # 우편번호 입력 시 5자리 여부 확인
			raise FieldValidationError("postal_code", "우편번호는 숫자 5자리로 입력해 주세요.")
		if postal_code and not default_address:  # 우편번호만 있고 기본 배송지가 비어 있는지 확인
			raise FieldValidationError("default_address", "우편번호를 입력했다면 기본 배송지도 함께 입력해 주세요.")

		repo = getattr(self, "user_repository", None) or getattr(self, "repo", None) or UserRepository()  # 레포지토리 인스턴스 확보
		current_user = repo.get_by_id(user_id)  # 현재 수정 대상 회원 조회
		if not current_user:  # 회원 레코드가 없는 경우 예외 발생
			raise FieldValidationError("name", "회원 정보를 찾을 수 없습니다.")

		store_name_arg = None  # 판매자 스토어명 수정 전달값 초기화
		if (current_user.role or "").upper() == "SELLER" and "store_name" in data:  # 판매자 폼에서 스토어명이 넘어온 경우 검증
			cleaned_store = (data.get("store_name") or "").strip()
			if not cleaned_store:
				raise FieldValidationError("store_name", "스토어명을 입력해 주세요.")

			current_store = (  # 기존 등록된 스토어명 확인
				current_user.seller_profile.store_name.strip()
				if current_user.seller_profile and current_user.seller_profile.store_name
				else ""
			)
			if cleaned_store.lower() != current_store.lower() and repo.exists_by_store_name(cleaned_store):  # 타 판매자와 스토어명 중복 여부 확인
				raise FieldValidationError("store_name", "이미 등록된 스토어명입니다.")
			store_name_arg = cleaned_store

		updated = repo.update_profile(  # 레포지토리를 통해 DB 업데이트 수행
			user_id,
			name=name,
			phone=phone,
			postal_code=postal_code or None,
			default_address=default_address or None,
			store_name=store_name_arg,
		)
		if not updated:  # DB 반영 실패 또는 대상 미존재 시 예외 발생
			raise FieldValidationError("name", "회원 정보를 찾을 수 없습니다.")

		return updated  # 갱신된 회원 객체 반환