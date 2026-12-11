-- =====================================================================
-- database.sql : 전체 테이블 생성 및 DB 코멘트 통합 스크립트 (PostgreSQL)
-- =====================================================================

-- 0. 메모 테이블 (memos)
CREATE TABLE IF NOT EXISTS memos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(120) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE memos IS '메모 데이터를 저장하는 테이블';
COMMENT ON COLUMN memos.id IS '메모 고유 번호(PK)';
COMMENT ON COLUMN memos.title IS '메모 제목(필수)';
COMMENT ON COLUMN memos.content IS '메모 본문(필수)';
COMMENT ON COLUMN memos.created_at IS '생성 일시';
COMMENT ON COLUMN memos.updated_at IS '수정 일시';


-- 1. 카테고리 테이블 (categories)
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    icon VARCHAR(20) NOT NULL DEFAULT '📦',
    sort_order INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

COMMENT ON TABLE categories IS '상품 카테고리 정보를 저장하는 테이블';
COMMENT ON COLUMN categories.id IS '카테고리 고유 번호(PK)';
COMMENT ON COLUMN categories.name IS '카테고리명';
COMMENT ON COLUMN categories.icon IS '카테고리 아이콘 이모지 또는 문자';
COMMENT ON COLUMN categories.sort_order IS '노출 정렬 순서';
COMMENT ON COLUMN categories.is_active IS '활성화 여부';


-- 2. 영상 쇼케이스 테이블 (videos)
CREATE TABLE IF NOT EXISTS videos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(120) NOT NULL,
    subtitle VARCHAR(255) NOT NULL DEFAULT '',
    duration VARCHAR(20) NOT NULL DEFAULT '01:00',
    badge VARCHAR(30) NOT NULL DEFAULT 'VIDEO',
    is_main BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INTEGER NOT NULL DEFAULT 0
);

COMMENT ON TABLE videos IS '시즌 미디어 및 룩북 영상 쇼케이스 테이블';
COMMENT ON COLUMN videos.id IS '영상 고유 번호(PK)';
COMMENT ON COLUMN videos.title IS '영상 제목';
COMMENT ON COLUMN videos.subtitle IS '영상 부제목 및 설명';
COMMENT ON COLUMN videos.duration IS '영상 재생 시간';
COMMENT ON COLUMN videos.badge IS '영상 상단 배지 문구';
COMMENT ON COLUMN videos.is_main IS '메인 대표 영상 여부';
COMMENT ON COLUMN videos.sort_order IS '노출 정렬 순서';


-- 3. 상품 테이블 (products)
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    name VARCHAR(120) NOT NULL,
    description VARCHAR(255) NOT NULL DEFAULT '',
    price INTEGER NOT NULL,
    original_price INTEGER,
    discount_rate INTEGER,
    badge VARCHAR(30) NOT NULL DEFAULT 'NEW',
    is_new BOOLEAN NOT NULL DEFAULT FALSE,
    is_recommended BOOLEAN NOT NULL DEFAULT FALSE,
    card_color VARCHAR(20) NOT NULL DEFAULT '#f1f5f9',
	image_url VARCHAR(255) NULL,  -- 상품 이미지 경로/URL 컬럼을 추가합니다.
	hit_count INTEGER NOT NULL DEFAULT 0,  -- 상품 상세 조회(hit) 누적 컬럼을 추가합니다.
	recommend_count INTEGER NOT NULL DEFAULT 0,  -- 회원 추천 누적 컬럼을 추가합니다.
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE products IS '스토어 상품 정보를 저장하는 테이블';
COMMENT ON COLUMN products.id IS '상품 고유 번호(PK)';
COMMENT ON COLUMN products.category_id IS '소속 카테고리 ID(categories.id FK, 삭제 시 NULL)';
COMMENT ON COLUMN products.name IS '상품명';
COMMENT ON COLUMN products.description IS '상품 설명';
COMMENT ON COLUMN products.price IS '판매가(원 단위)';
COMMENT ON COLUMN products.original_price IS '정가(원 단위)';
COMMENT ON COLUMN products.discount_rate IS '할인율(%)';
COMMENT ON COLUMN products.badge IS '상품 배지 문구(NEW, BEST 등)';
COMMENT ON COLUMN products.is_new IS '신상품 노출 여부';
COMMENT ON COLUMN products.is_recommended IS '추천 상품 노출 여부';
COMMENT ON COLUMN products.card_color IS '상품 카드 썸네일 배경 색상 코드';
COMMENT ON COLUMN products.image_url IS '상품 대표 이미지 경로 또는 URL';  -- image_url 컬럼 코멘트를 등록합니다.
COMMENT ON COLUMN products.hit_count IS '상품 상세 조회(hit) 누적 수';  -- hit_count 컬럼 코멘트를 등록합니다.
COMMENT ON COLUMN products.recommend_count IS '회원 추천 누적 수';  -- recommend_count 컬럼 코멘트를 등록합니다.
COMMENT ON COLUMN products.created_at IS '등록 일시';


-- 4. 회원 테이블 (users)
CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255),
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(30),
    role VARCHAR(20) NOT NULL DEFAULT 'BUYER',
    grade VARCHAR(20) NOT NULL DEFAULT 'BRONZE',
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    postal_code VARCHAR(20),
    default_address VARCHAR(255),
    agreed_terms_at TIMESTAMPTZ,
    agreed_privacy_at TIMESTAMPTZ,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE users IS '회원 기본 정보, 역할, 등급 및 계정 상태 테이블';
COMMENT ON COLUMN users.id IS '회원 고유 번호(PK)';
COMMENT ON COLUMN users.email IS '로그인 및 식별용 이메일';
COMMENT ON COLUMN users.password_hash IS '해시 처리된 비밀번호(소셜 전용 계정은 NULL 가능)';
COMMENT ON COLUMN users.name IS '회원 이름 또는 표시명';
COMMENT ON COLUMN users.phone IS '연락처';
COMMENT ON COLUMN users.role IS '회원 역할(BUYER, SELLER, ADMIN)';
COMMENT ON COLUMN users.grade IS '회원 등급(BRONZE, SILVER, GOLD, VIP)';
COMMENT ON COLUMN users.status IS '계정 상태(ACTIVE, DORMANT, SUSPENDED, WITHDRAWN)';
COMMENT ON COLUMN users.postal_code IS '기본 배송지 우편번호';
COMMENT ON COLUMN users.default_address IS '기본 배송지 주소';
COMMENT ON COLUMN users.agreed_terms_at IS '이용약관 동의 일시';
COMMENT ON COLUMN users.agreed_privacy_at IS '개인정보 처리방침 동의 일시';
COMMENT ON COLUMN users.last_login_at IS '마지막 로그인 일시';
COMMENT ON COLUMN users.created_at IS '가입 일시';
COMMENT ON COLUMN users.updated_at IS '수정 일시';


-- 5. 판매자 부가 정보 테이블 (seller_profiles)
CREATE TABLE IF NOT EXISTS seller_profiles (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    store_name VARCHAR(120) NOT NULL,
    business_number VARCHAR(30),
    is_verified BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE seller_profiles IS '판매자 회원 부가 정보 및 입점 승인 상태 테이블';
COMMENT ON COLUMN seller_profiles.id IS '판매자 프로필 고유 번호(PK)';
COMMENT ON COLUMN seller_profiles.user_id IS '연결된 회원 ID(users.id FK)';
COMMENT ON COLUMN seller_profiles.store_name IS '스토어명';
COMMENT ON COLUMN seller_profiles.business_number IS '사업자등록번호';
COMMENT ON COLUMN seller_profiles.is_verified IS '판매자 승인 여부';
COMMENT ON COLUMN seller_profiles.created_at IS '등록 일시';
COMMENT ON COLUMN seller_profiles.updated_at IS '수정 일시';


-- 6. 소셜 로그인 연동 테이블 (social_accounts)
CREATE TABLE IF NOT EXISTS social_accounts (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    provider VARCHAR(20) NOT NULL,
    provider_user_id VARCHAR(255) NOT NULL,
    provider_email VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_social_provider_user UNIQUE (provider, provider_user_id)
);

COMMENT ON TABLE social_accounts IS '소셜 로그인(SNS) 계정 연동 테이블';
COMMENT ON COLUMN social_accounts.id IS '소셜 연동 고유 번호(PK)';
COMMENT ON COLUMN social_accounts.user_id IS '연결된 회원 ID(users.id FK)';
COMMENT ON COLUMN social_accounts.provider IS '소셜 제공자(GOOGLE, KAKAO, NAVER)';
COMMENT ON COLUMN social_accounts.provider_user_id IS '외부 소셜 플랫폼 회원 고유 ID';
COMMENT ON COLUMN social_accounts.provider_email IS '소셜 계정 이메일';
COMMENT ON COLUMN social_accounts.created_at IS '연동 일시';

CREATE TABLE product_recommendations (  -- 회원별 상품 추천 이력 테이블을 생성합니다.
    id SERIAL PRIMARY KEY,  -- 추천 이력 고유 번호(기본 키)입니다.
    user_id INTEGER NOT NULL REFERENCES users( id ) ON DELETE CASCADE,  -- 추천을 누른 회원 ID(외래 키, 회원 삭제 시 함께 삭제)입니다.
    product_id INTEGER NOT NULL REFERENCES products( id ) ON DELETE CASCADE,  -- 추천 대상 상품 ID(외래 키, 상품 삭제 시 함께 삭제)입니다.
    created_at TIMESTAMP NULL,  -- 추천 등록 일시입니다.
    CONSTRAINT uq_product_recommendation_user_product UNIQUE ( user_id, product_id )  -- 동일 회원의 동일 상품 중복 추천을 방지합니다.
);

COMMENT ON TABLE product_recommendations IS '회원별 상품 추천 이력 테이블';  -- 테이블 코멘트를 등록합니다.
COMMENT ON COLUMN product_recommendations.id IS '추천 이력 고유 번호(기본 키)';  -- id 컬럼 코멘트를 등록합니다.
COMMENT ON COLUMN product_recommendations.user_id IS '추천 회원 고유 번호(외래 키)';  -- user_id 컬럼 코멘트를 등록합니다.
COMMENT ON COLUMN product_recommendations.product_id IS '추천 대상 상품 고유 번호(외래 키)';  -- product_id 컬럼 코멘트를 등록합니다.
COMMENT ON COLUMN product_recommendations.created_at IS '추천 등록 일시';  -- created_at 컬럼 코멘트를 등록합니다.

CREATE TABLE IF NOT EXISTS carts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

COMMENT ON TABLE carts IS '회원별 장바구니 헤더 데이터를 저장하는 테이블';
COMMENT ON COLUMN carts.id IS '장바구니 고유 번호(PK)';
COMMENT ON COLUMN carts.user_id IS '회원 고유 번호(FK, 회원당 1개)';
COMMENT ON COLUMN carts.created_at IS '생성 일시';
COMMENT ON COLUMN carts.updated_at IS '수정 일시';

CREATE TABLE IF NOT EXISTS cart_items (
    id SERIAL PRIMARY KEY,
    cart_id INTEGER NOT NULL REFERENCES carts(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    quantity INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_cart_item_cart_product UNIQUE (cart_id, product_id)
);

COMMENT ON TABLE cart_items IS '장바구니에 담긴 개별 상품 및 수량 데이터를 저장하는 테이블';
COMMENT ON COLUMN cart_items.id IS '장바구니 항목 고유 번호(PK)';
COMMENT ON COLUMN cart_items.cart_id IS '소속 장바구니 고유 번호(FK)';
COMMENT ON COLUMN cart_items.product_id IS '상품 고유 번호(FK)';
COMMENT ON COLUMN cart_items.quantity IS '담은 수량(기본 1)';
COMMENT ON COLUMN cart_items.created_at IS '생성 일시';
COMMENT ON COLUMN cart_items.updated_at IS '수정 일시';