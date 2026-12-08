# Python Web Project (`python_web`)

Flask, Jinja2, PostgreSQL, SQLAlchemy를 기반으로 구축한 웹 프로젝트입니다.
초기 세팅 과정, 폴더 구조, 계층형 아키텍처, 주요 기능, 최근 작업 내역 및 향후 개발 로드맵을 기록합니다.

---

## 🎯 프로젝트 목표 & 역량 확장 방향
본 프로젝트는 양방향 쇼핑몰 서비스를 직접 설계·구축하며, 실무 Python 백엔드 개발에서 요구되는 **API 설계, 외부 시스템 연동(REST API·배치), 데이터 파이프라인, AI(LLM) 서비스 통합 및 컨테이너 기반 운영 배포** 역량을 실전 수준으로 구현하는 것을 목표로 합니다.

- **Backend & API**: `Python`, `Flask` → `FastAPI`, `SQLAlchemy` 기반 계층형 아키텍처(`Route`–`Service`–`Repository`–`Model`) 및 핵심 비즈니스 로직 구현
- **Database & Cache**: `PostgreSQL`, `Redis`, `Vector DB` 기반 관계형 데이터 모델링, 단일 트랜잭션 처리 및 캐싱/검색 확장
- **External Integration & Batch**: 소셜 로그인·결제·주소 등 외부 REST API 연동 및 주문 만료/정산 등 배치 작업 구현
- **AI / LLM Integration**: `LLM API (Gemini / OpenAI)`, `LangChain` 기반 리뷰 요약 및 자연어 상품 추천 기능 연동
- **Infra, Test & Docs**: `Linux`, `Docker`, `Git`, `pytest` 기반 테스트 코드 작성, 문서화 및 컨테이너 배포

---

## 1. 개발 환경
- **OS:** Windows
- **Editor:** VS Code
- **Language:** Python 3.14.10
- **Framework:** Flask / Jinja2 (향후 FastAPI 비동기 API 확장 예정)
- **Database:** PostgreSQL (pgAdmin 4), SQLAlchemy ORM
- **Version Control:** Git (2.56.1) / GitHub (`https://github.com/kangbj1026/python_web.git`)

---

## 2. 초기 세팅 및 실행 방법

### ① GitHub 저장소 복제 (Clone)
cd E:\project\python
git clone https://github.com/kangbj1026/python_web.git

### ② 가상환경 생성 및 패키지 설치
cd python_web
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

### ③ 브랜치 생성 및 앱 실행
git checkout -b feature/user-auth
python backend/app.py

---

## 3. 프로젝트 폴더 구조 (`python_web`)

`backend/`(모델, 레포지토리, 서비스, 라우트, 앱/설정)와 `frontend/`(정적 CSS/JS, HTML 템플릿)로 분리되어 있습니다.
```
python_web/
├── backend/
│   ├── category/
│   │   ├── category_repository.py
│   │   └── category_service.py
│   ├── db/
│   │   ├── connection.py
│   │   └── session.py
│   ├── main/
│   │   ├── main_JPA_repositories.py # SQLAlchemy ORM 기반 메인 데이터 조회
│   │   ├── main_routes.py           # 메인(/) 라우팅
│   │   └── main_service.py          # 메인 화면 비즈니스 로직
│   ├── models/
│   │   ├── __init__.py              # 중앙 모델 패키지
│   │   ├── memo.py                  # 메모 도메인/데이터 모델
│   │   └── user.py                  # 회원(User), 판매자(SellerProfile), 소셜(SocialAccount) 모델
│   ├── product/
│   │   ├── product_repository.py
│   │   ├── product_routes.py        # 상품 목록(/products/), 상세(/products/<id>) 라우팅
│   │   └── product_service.py
│   ├── repositories/
│   │   ├── main_repositories.py     # SQL 쿼리 직접 실행 기반 메인 데이터 조회
│   │   └── memo_repo.py             # 메모 데이터 접근 계층
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── category_routes.py       # 카테고리(/categories) 라우팅
│   │   └── memo_routes.py           # 메모 목록/수정 등 라우팅
│   ├── services/
│   │   ├── __init__.py
│   │   └── memo_service.py          # 메모 비즈니스 로직
│   ├── user/
│   │   ├── user_repository.py       # 회원·판매자 프로필·소셜 계정 DB 트랜잭션 처리
│   │   ├── user_routes.py           # 회원가입(/register), 로그인 등 회원 라우팅
│   │   └── user_service.py          # 회원 입력값 검증(FieldValidationError) 및 가입/인증 로직
│   ├── __init__.py
│   ├── app.py                       # Flask 앱 생성, 블루프린트 등록 및 실행 진입점
│   └── config.py                    # 환경 변수 및 설정 관리
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css            # 공통 변수, 반응형 레이아웃, 쇼핑몰 스타일
│   │   └── js/
│   │       └── main.js              # 프론트엔드 인터랙션 스크립트
│   └── templates/
│       ├── auth/
│       │   └── register.html        # 구매자/판매자 회원가입 화면 및 입력 자동 포맷팅
│       ├── base.html                # 공통 헤더·푸터 및 블록 레이아웃
│       ├── categories.html          # 카테고리 페이지
│       ├── edit_memo.html           # 메모 수정 페이지
│       ├── index.html               # 쇼핑몰 메인 페이지
│       ├── memos_index.html         # 메모 목록 페이지
│       ├── product_detail.html      # 상품 상세 페이지
│       └── products.html            # 전체 상품 목록 페이지
├── .env                             # 로컬 환경 변수 (DB 접속 정보, 비밀키 등 / Git 제외)
├── .env.example                     # 환경 변수 양식
├── .gitignore                       # Git 제외 목록
├── README.md                        # 프로젝트 문서
└── requirements.txt                 # 설치 패키지 목록
```
---

## 4. 아키텍처 및 최근 작업 내역

- **계층 분리 (`Route → Service → Repository`):**
  - 클래스 기반 `Repository` 및 `Service` 계층 전환과 `SessionLocal` 세션 팩토리 주입 구조 적용
  - `main`, `category`, `product`, `user` 도메인별 라우트·서비스·레포지토리 분리 및 중앙 모델 패키지 구성
- **회원 도메인 모델링 및 구매자·판매자 가입 트랜잭션 구현 (최근 작업):**
  - `User`(역할 `BUYER`/`SELLER`/`ADMIN`, 등급 `BRONZE`~`VIP`, 계정 상태), `SellerProfile`, `SocialAccount` ORM 모델 설계
  - `UserRepository.create_user()` 단일 트랜잭션 내에서 일반 회원(`User`) 생성과 `SELLER` 역할의 `SellerProfile` 저장을 원자적으로 처리하도록 구현
  - 커스텀 `FieldValidationError(field, message)` 예외 체계를 정비하여 서버 검증 실패 시 프론트엔드 `alert()` 안내 및 해당 입력 필드 자동 포커스 연결
  - `register.html` 내 휴대폰 번호 및 사업자등록번호(`000-00-00000`) 클라이언트 자동 하이픈 포맷팅 적용
- **데이터 직렬화 및 화면 구성:**
  - 공용 상품 직렬화 유틸(`serialize_product`) 및 가격 포맷팅(`format_price`) 통일
  - `index.html` 신상품·추천 상품 카드 상세 페이지(`/products/<id>`) 연결, 카테고리 이동 및 모바일 반응형 레이아웃 유지

---

## 5. 향후 개발 로드맵 (회원 관리 우선 진행)

1. **회원가입 마무리 및 백엔드 인증 로직:** 판매자 필수 입력 검증 보완, 회원가입 최종 동작 검증, 비밀번호 해싱/중복 검증 기반 로그인·로그아웃 서비스 및 라우트 구현
2. **로그인·마이페이지 프론트엔드 화면:** 로그인 템플릿 작성, 세션 기반 헤더 상태 반영 및 마이페이지 구현
3. **등급·구매자·판매자 권한 및 SNS 연동:** 역할별 접근 제어, 등급 산정/혜택 기준, 소셜 로그인(`Google`, `Kakao`, `Naver` 등) 확장
4. **상품 도메인 고도화(이미지·조회수·회원 추천):** `Product` 모델 및 직렬화(`serialize_product`) 확장, 상품 이미지 렌더링, 상세 조회 hit 수 반영 및 회원 추천 기능 구현
5. **장바구니·주문 핵심 도메인 구현:** `Cart`/`CartItem` 및 `Order`/`OrderItem` 모델 추가, 수량·합계 계산과 재고 차감·주문 생성 단일 트랜잭션 및 목록/상세/주문 화면 연결
6. **외부 API 연동·배치·FastAPI 확장:** 결제/주소 등 외부 API 연동, 정산·미결제 처리 배치 작업 및 FastAPI 비동기 엔드포인트 확장
7. **LLM 연동·테스트·컨테이너 배포:** 상품 리뷰 요약/추천 기능, `pytest` 테스트 코드 작성 및 Docker Compose 기반 운영 배포