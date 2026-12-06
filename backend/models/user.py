from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from backend.db.session import Base


def _utcnow() -> datetime:
    """UTC 기준 현재 시각을 반환합니다."""
    return datetime.now(timezone.utc)


class User(Base):
    """회원 기본 정보, 역할, 등급 및 계정 상태 모델"""

    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True, comment="회원 고유 번호(PK)")
    email = Column(String(255), nullable=False, unique=True, comment="로그인 및 식별용 이메일")
    password_hash = Column(
        String(255),
        nullable=True,
        comment="해시 처리된 비밀번호(소셜 전용 계정은 NULL 가능)",
    )
    name = Column(String(100), nullable=False, comment="회원 이름 또는 표시명")
    phone = Column(String(30), nullable=True, comment="연락처")
    role = Column(
        String(20),
        nullable=False,
        default="BUYER",
        comment="회원 역할(BUYER, SELLER, ADMIN)",
    )
    grade = Column(
        String(20),
        nullable=False,
        default="BRONZE",
        comment="회원 등급(BRONZE, SILVER, GOLD, VIP)",
    )
    status = Column(
        String(20),
        nullable=False,
        default="ACTIVE",
        comment="계정 상태(ACTIVE, DORMANT, SUSPENDED, WITHDRAWN)",
    )
    postal_code = Column(String(20), nullable=True, comment="기본 배송지 우편번호")
    default_address = Column(String(255), nullable=True, comment="기본 배송지 주소")
    agreed_terms_at = Column(DateTime(timezone=True), nullable=True, comment="이용약관 동의 일시")
    agreed_privacy_at = Column(
        DateTime(timezone=True),
        nullable=True,
        comment="개인정보 처리방침 동의 일시",
    )
    last_login_at = Column(DateTime(timezone=True), nullable=True, comment="마지막 로그인 일시")
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        comment="가입 일시",
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        onupdate=_utcnow,
        comment="수정 일시",
    )

    # 1:1 판매자 프로필 관계 (판매자 역할일 때 사용)
    seller_profile = relationship(
        "SellerProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )

    # 1:N 소셜 계정 연동 관계
    social_accounts = relationship(
        "SocialAccount",
        back_populates="user",
        cascade="all, delete-orphan",
    )


class SellerProfile(Base):
    """판매자 회원 부가 정보 및 입점 승인 상태 모델"""

    __tablename__ = "seller_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="판매자 프로필 고유 번호(PK)")
    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        comment="연결된 회원 ID(users.id FK)",
    )
    store_name = Column(String(120), nullable=False, comment="스토어명")
    business_number = Column(String(30), nullable=True, comment="사업자등록번호")
    is_verified = Column(
        Boolean,
        nullable=False,
        default=False,
        comment="판매자 승인 여부",
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        comment="등록 일시",
    )
    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        onupdate=_utcnow,
        comment="수정 일시",
    )

    user = relationship("User", back_populates="seller_profile")


class SocialAccount(Base):
    """소셜 로그인(SNS) 계정 연동 모델"""

    __tablename__ = "social_accounts"
    __table_args__ = (
        UniqueConstraint("provider", "provider_user_id", name="uq_social_provider_user"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True, comment="소셜 연동 고유 번호(PK)")
    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        comment="연결된 회원 ID(users.id FK)",
    )
    provider = Column(
        String(20),
        nullable=False,
        comment="소셜 제공자(GOOGLE, KAKAO, NAVER)",
    )
    provider_user_id = Column(
        String(255),
        nullable=False,
        comment="외부 소셜 플랫폼 회원 고유 ID",
    )
    provider_email = Column(String(255), nullable=True, comment="소셜 계정 이메일")
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=_utcnow,
        comment="연동 일시",
    )

    user = relationship("User", back_populates="social_accounts")