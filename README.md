# Python Web Project (`python_web`)

Flask, Jinja2, PostgreSQL, SQLAlchemy를 기반으로 구축한 웹 프로젝트입니다.
초기 세팅 과정, 폴더 구조, 계층형 아키텍처, 주요 기능 및 최근 작업 내역을 기록합니다.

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

`backend/`(모델, 레포지토리, 서비스, 라우트, 앱/설정)와 `frontend/`(정적 CSS/JS, HTML 템플릿)로 분리되어 있습니다[cite: 2].

```text
python_web/
├── backend/
│   ├── models/
│   │   └── memo.py                 # 메모 도메인/데이터 모델
│   ├── repositories/
│   │   ├── main_JPA_repositories.py # SQLAlchemy ORM 기반 메인 데이터 조회 (JPA 스타일)
│   │   ├── main_repositories.py     # SQL 쿼리 직접 실행 기반 메인 데이터 조회 (MyBatis 스타일)
│   │   └── memo_repo.py             # 메모 데이터 접근 계층
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── main_routes.py           # 메인(/), 카테고리(/categories) 등 라우팅
│   │   └── memo_routes.py           # 메모 목록/수정 등 라우팅
│   ├── services/
│   │   ├── __init__.py
│   │   ├── main_service.py          # 메인 화면 비즈니스 로직 및 데이터 가공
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
│       └── memos_index.html         # 메모 목록 페이지
├── .env                             # 로컬 환경 변수 (DB 접속 정보, 비밀키 등 / Git 제외)
├── .env.example                     # 환경 변수 양식
├── .gitignore                       # Git 제외 목록
├── README.md                        # 프로젝트 문서
└── requirements.txt                 # 설치 패키지 목록
[cite: 2]
```
---

## 4. 아키텍처 및 최근 작업 내역

- **계층 분리 (`Route → Service → Repository`):**
  - `main_routes.py` → `main_service.py` → `main_repositories.py` / `main_JPA_repositories.py` 구조로 역할 분리[cite: 2]
  - `memo_routes.py` → `memo_service.py` → `memo_repo.py` (`models/memo.py`) 구조로 메모 기능 유지[cite: 2]
- **데이터 접근 방식 병행:**
  - SQL 직접 실행 방식(`main_repositories.py`)과 SQLAlchemy ORM 방식(`main_JPA_repositories.py`)을 구성해 PostgreSQL 연동[cite: 2]
- **프론트엔드 및 화면 구성:**
  - `base.html` 레이아웃 상속 구조와 `frontend/static/css/style.css` 분리 적용[cite: 2]
  - 상단 헤더, 영상 쇼케이스, 카테고리, 최신/추천 상품, 푸터를 갖춘 쇼핑몰 메인(`index.html`) 및 카테고리 페이지(`categories.html`) 구성[cite: 2]
  - 모바일(작은 화면) 기준 헤더·여백·줄바꿈 등 반응형 스타일 보완