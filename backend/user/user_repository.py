import re
from datetime import datetime, timezone  # 타임존이 포함된 현재 시각 기록을 위해 불러옵니다.
from sqlalchemy.orm import Session, sessionmaker, selectinload  # 세션, 세션 팩토리, 관계 미리 로딩(selectinload)을 불러옵니다.
from sqlalchemy import func
from backend.db.session import SessionLocal  # DB 세션을 생성하는 기본 세션 팩토리를 불러옵니다.
from backend.models.user import SellerProfile, SocialAccount, User  # 회원 관련 ORM 모델들을 불러옵니다.


class UserRepository:  # 회원(users, seller_profiles, social_accounts) DB 조회 및 저장을 담당하는 레포지토리 클래스입니다.

	def __init__(self, session_factory: sessionmaker | None = None):  # 테스트나 외부 주입을 고려해 세션 팩토리를 받습니다.
		self.session_factory = session_factory or SessionLocal  # 전달받은 세션 팩토리가 없으면 기본 SessionLocal을 사용합니다.

	def get_by_id(self, user_id: int) -> User | None:  # 회원 기본키(id)로 단건 회원을 조회합니다.
		with self.session_factory() as session:  # 요청 단위로 세션을 열고 블록 종료 시 자동 반환합니다.
			return (
				session.query(User)
				.options(
					selectinload(User.seller_profile),  # 세션 종료 후에도 판매자 프로필을 안전하게 읽도록 미리 로딩합니다.
					selectinload(User.social_accounts),  # 세션 종료 후에도 소셜 계정 목록을 안전하게 읽도록 미리 로딩합니다.
				)
				.filter(User.id == user_id)
				.first()
			)

	def get_by_email(self, email: str) -> User | None:  # 이메일로 단건 회원을 조회합니다.
		normalized_email = email.strip().lower()  # 대소문자 및 앞뒤 공백 차이로 인한 중복/누락을 막기 위해 정규화합니다.
		with self.session_factory() as session:  # DB 세션을 엽니다.
			return session.query(User).filter(User.email == normalized_email).first()  # 정규화된 이메일과 일치하는 회원을 찾습니다.

	def get_by_social(self, provider: str, provider_user_id: str) -> User | None:  # SNS 제공자와 외부 고유 ID로 연동된 회원을 조회합니다.
		normalized_provider = provider.strip().upper()  # 제공자명을 대문자로 통일합니다(예: GOOGLE, KAKAO, NAVER).
		with self.session_factory() as session:  # DB 세션을 엽니다.
			social = (  # social_accounts 테이블에서 소셜 연동 레코드를 먼저 조회합니다.
				session.query(SocialAccount)
				.filter(
					SocialAccount.provider == normalized_provider,  # 소셜 제공자 일치 조건
					SocialAccount.provider_user_id == provider_user_id.strip(),  # 소셜 플랫폼 고유 회원 ID 일치 조건
				)
				.first()
			)
			if not social:  # 연동된 소셜 계정이 없으면 None을 반환합니다.
				return None
			return session.query(User).filter(User.id == social.user_id).first()  # 연동된 회원의 User 객체를 조회해 반환합니다.

	def create_user(  # 신규 회원 레코드를 생성하고 선택적으로 판매자 프로필 또는 소셜 연동 정보를 함께 저장합니다.
		self,
		*,
		email: str,  # 가입 이메일
		password_hash: str | None,  # 해시된 비밀번호(소셜 전용 계정은 None 가능)
		name: str,  # 회원 이름 또는 표시명
		phone: str | None = None,  # 연락처(선택)
		role: str = "BUYER",  # 회원 역할(기본값 BUYER)
		grade: str = "BRONZE",  # 회원 등급(기본값 BRONZE)
		status: str = "ACTIVE",  # 계정 상태(기본값 ACTIVE)
		postal_code: str | None = None,  # 기본 배송지 우편번호(선택)
		default_address: str | None = None,  # 기본 배송지 주소(선택)
		agreed_terms: bool = False,  # 이용약관 동의 여부
		agreed_privacy: bool = False,  # 개인정보 처리방침 동의 여부
		seller_info: dict | None = None,  # 판매자 가입 시 전달되는 스토어명/사업자번호 등 부가 정보
		social_info: dict | None = None,  # 소셜 로그인 가입 시 전달되는 provider/provider_user_id/provider_email
	) -> User:
		now = datetime.now(timezone.utc)  # 약관 동의 시각 및 가입 시각 기록용 UTC 현재 시각입니다.
		normalized_email = email.strip().lower()  # 이메일을 소문자·공백 제거 형태로 통일합니다.
		normalized_role = role.strip().upper()  # 역할을 대문자로 정규화합니다.

		with self.session_factory() as session:  # 트랜잭션 처리를 위해 세션을 엽니다.
			user = User(  # users 테이블에 들어갈 ORM 인스턴스를 생성합니다.
				email=normalized_email,
				password_hash=password_hash,
				name=name.strip(),
				phone=phone.strip() if phone else None,  # 전화번호가 있으면 앞뒤 공백 제거 후 저장합니다.
				role=normalized_role,
				grade=grade.strip().upper(),  # 등급도 대문자로 통일합니다.
				status=status.strip().upper(),  # 계정 상태도 대문자로 통일합니다.
				postal_code=postal_code.strip() if postal_code else None,
				default_address=default_address.strip() if default_address else None,
				agreed_terms_at=now if agreed_terms else None,  # 약관 동의 시 현재 시각을 기록합니다.
				agreed_privacy_at=now if agreed_privacy else None,  # 개인정보 동의 시 현재 시각을 기록합니다.
			)
			session.add(user)  # 세선에 신규 User 객체를 추가합니다.
			session.flush()  # user.id(PK)를 먼저 확보하기 위해 flush를 실행합니다.

			if normalized_role == "SELLER" and seller_info:  # 판매자 역할이고 판매자 부가 정보가 있으면 seller_profiles를 함께 생성합니다.
				seller_profile = SellerProfile(
					user_id=user.id,  # 방금 생성된 회원의 ID를 외래키로 연결합니다.
					store_name=seller_info["store_name"].strip(),  # 스토어명 저장
					business_number=(  # 사업자등록번호가 있으면 공백 제거 후 저장합니다.
						seller_info["business_number"].strip()
						if seller_info.get("business_number")
						else None
					),
					is_verified=False,  # 초기 가입 시 관리자 승인 전이므로 False로 둡니다.
				)
				session.add(seller_profile)  # 판매자 프로필 객체를 세션에 추가합니다.

			if social_info:  # 소셜 로그인 연동 정보가 있으면 social_accounts 테이블에 함께 저장합니다.
				social_account = SocialAccount(
					user_id=user.id,  # 연결할 회원 ID
					provider=social_info["provider"].strip().upper(),  # 소셜 제공자명
					provider_user_id=social_info["provider_user_id"].strip(),  # 소셜 플랫폼 고유 ID
					provider_email=(  # 소셜 계정 이메일이 있으면 정규화해 저장합니다.
						social_info["provider_email"].strip().lower()
						if social_info.get("provider_email")
						else None
					),
				)
				session.add(social_account)  # 소셜 연동 객체를 세션에 추가합니다.

			session.commit()  # 모든 변경사항을 DB에 커밋합니다.
			return (  # 커밋 후 세션이 닫히기 전에 관련 관계 속성까지 미리 로딩한 User 객체를 반환합니다.
				session.query(User)
				.options(
					selectinload(User.seller_profile),
					selectinload(User.social_accounts),
				)
				.filter(User.id == user.id)
				.first()
			)

	def add_social_account(  # 기존 회원 계정에 새 소셜 로그인 계정을 추가로 연동합니다.
		self,
		user_id: int,
		provider: str,
		provider_user_id: str,
		provider_email: str | None = None,
	) -> SocialAccount:
		with self.session_factory() as session:  # DB 세션을 엽니다.
			social = SocialAccount(  # 새 소셜 연동 레코드를 생성합니다.
				user_id=user_id,
				provider=provider.strip().upper(),
				provider_user_id=provider_user_id.strip(),
				provider_email=provider_email.strip().lower() if provider_email else None,
			)
			session.add(social)  # 세션에 추가합니다.
			session.commit()  # DB에 반영합니다.
			session.refresh(social)  # 생성된 PK 및 기본값을 반영합니다.
			return social  # 연동 레코드를 반환합니다.

	def update_last_login(self, user_id: int) -> None:  # 로그인 성공 시 회원의 마지막 로그인 시각(last_login_at)을 갱신합니다.
		with self.session_factory() as session:  # DB 세션을 엽니다.
			user = session.query(User).filter(User.id == user_id).first()  # 대상 회원을 조회합니다.
			if user:  # 회원이 존재할 때만 시각을 업데이트합니다.
				user.last_login_at = datetime.now(timezone.utc)  # 현재 UTC 시각으로 갱신합니다.
				session.commit()  # 변경사항을 DB에 저장합니다.

	# [추가] UserRepository 클래스 내부에 메서드 추가 (기존 get_by_id, get_by_email, create_user 등 유지)
	def exists_by_store_name(self, store_name: str) -> bool:
		normalized_name = (store_name or "").strip().lower()
		if not normalized_name:
			return False
		with self.session_factory() as session:
			return (
				session.query(SellerProfile.id)
				.filter(func.lower(func.trim(SellerProfile.store_name)) == normalized_name)
				.first()
				is not None
			)

	# [추가] UserRepository 클래스 내부에 메서드 추가 (기존 메서드 유지)
	def exists_by_business_number(self, business_number: str) -> bool:
		digits = re.sub(r"\D", "", business_number or "")
		if not digits:
			return False
		with self.session_factory() as session:
			profiles = session.query(SellerProfile.business_number).filter(SellerProfile.business_number.isnot(None)).all()
			return any(re.sub(r"\D", "", row.business_number or "") == digits for row in profiles)

	# UserRepository 클래스 내부에 추가
	def update_profile(
		self,
		user_id: int,
		*,
		name: str,
		phone: str | None = None,
		postal_code: str | None = None,
		default_address: str | None = None,
		store_name: str | None = None,
	):
		with self.session_factory() as session:
			user = (
				session.query(User)
				.options(selectinload(User.seller_profile))
				.filter(User.id == user_id)
				.first()
			)
			if not user:
				return None

			user.name = name
			user.phone = phone
			user.postal_code = postal_code
			user.default_address = default_address

			if (user.role or "").upper() == "SELLER" and store_name is not None:
				if user.seller_profile:
					user.seller_profile.store_name = store_name
				else:
					session.add(
						SellerProfile(
							user_id=user.id,
							store_name=store_name,
							is_verified=False,
						)
					)

			session.commit()
			return (
				session.query(User)
				.options(selectinload(User.seller_profile), selectinload(User.social_accounts))
				.filter(User.id == user.id)
				.first()
			)