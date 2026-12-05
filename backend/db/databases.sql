-- 메모 데이터를 저장할 memos 테이블 생성
CREATE TABLE IF NOT EXISTS memos (
    id SERIAL PRIMARY KEY,                        -- 자동 증가하는 고유 번호
    title VARCHAR(120) NOT NULL,                  -- 메모 제목 (필수)
    content TEXT NOT NULL,                        -- 메모 본문 (필수)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- 생성 일시
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- 수정 일시
);

-- 1. 카테고리 테이블
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    icon VARCHAR(20) NOT NULL DEFAULT '📦',
    sort_order INTEGER NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- 2. 영상 쇼케이스 테이블
CREATE TABLE IF NOT EXISTS videos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(120) NOT NULL,
    subtitle VARCHAR(255) NOT NULL DEFAULT '',
    duration VARCHAR(20) NOT NULL DEFAULT '01:00',
    badge VARCHAR(30) NOT NULL DEFAULT 'VIDEO',
    is_main BOOLEAN NOT NULL DEFAULT FALSE,
    sort_order INTEGER NOT NULL DEFAULT 0
);

-- 3. 상품 테이블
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
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);