# Python Web Project (`python_web`)

Flask, Jinja2, PostgreSQL, SQLAlchemy를 기반으로 구축한 웹 프로젝트입니다.
초기 세팅 과정, 폴더 구조, 계층형 아키텍처, 주요 기능, 최근 작업 내역 및 향후 개발 로드맵을 기록합니다.

---

## 1. 개발 환경
- **OS:** Windows
- **Editor:** VS Code
- **Language:** Python 3.14.10
- **Framework:** Flask / Jinja2
- **Database:** PostgreSQL (pgAdmin 4)
- **Version Control:** Git (2.56.1) / GitHub (`https://github.com/kangbj1026/python_web.git`)

---

## 2. 초기 세팅 및 실행 방법

### ① GitHub 저장소 복제 (Clone)
```powershell
cd E:\project\python
git clone [https://github.com/kangbj1026/python_web.git](https://github.com/kangbj1026/python_web.git)
```

### ② 가상환경 생성 및 패키지 설치
```powershell
cd python_web
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### ③ 브랜치 생성 및 앱 실행
```powershell
git checkout -b feature/init-test
python app.py
```

---

## 3. 프로젝트 폴더 구조 (`python_web`)

`backend/`(모델, 레포지토리, 서비스, 라우트, 앱/설정)와 `frontend/`(정적 CSS/JS, HTML 템플릿)로 분리되어 있습니다.

```text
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
│   │   └── memo.py                  # 메모 도메인/데이터 모델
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
  - `main`, `category`, `product` 도메인별 라우트·서비스·레포지토리 분리 및 중앙 모델 패키지 구성
- **데이터 직렬화 및 안정성 개선:**
  - 공용 상품 직렬화 유틸(`serialize_product`) 및 가격 포맷팅(`format_price`) 통일
  - 인스턴스 메서드 `self` 시그니처 정비 및 `TypeError` / `ValueError` 예외 처리 개선
- **프론트엔드 및 화면 구성:**
  - `index.html`의 신상품·추천 상품 카드에서 `/products/<id>` 상세 페이지로 이동하는 링크 연결
  - 카테고리 페이지 이동 및 상품 상세 조회 흐름 구성
  - `base.html` 레이아웃 상속 및 모바일 반응형 스타일 유지

---

## 5. 향후 개발 로드맵 (회원 관리 우선 진행)

1. **회원 테이블 및 모델 설계 (`users`, 판매자 부가정보, SNS 연동 테이블):** 역할(`BUYER` / `SELLER` / `ADMIN`), 등급(`BRONZE` / `SILVER` / `GOLD` / `VIP`), 계정 상태, 약관 동의/배송지/판매자 정보 정의
2. **회원가입 및 백엔드 인증 로직:** 비밀번호 해싱, 중복 검증, 회원가입/로그인/로그아웃 서비스 및 라우트 구현
3. **회원가입·로그인 프론트엔드 화면:** 로그인/회원가입 템플릿 작성 및 세션 기반 헤더 상태 반영
4. **등급·구매자·판매자 권한 및 SNS 연동:** 역할별 접근 제어, 등급 산정/혜택 기준, 소셜 로그인(`Google`, `Kakao`, `Naver` 등) 확장
5. **후속 커머스/관리자 기능:** 상품 이미지 컬럼 및 저장소 연동, 장바구니·주문/결제, 관리자(상품·카테고리·영상 등록) 기능 순차 확장

