# Python Web Project (`python_web`)

FastAPI와 PostgreSQL을 연동해 만드는 파이썬 웹 프로젝트입니다.
이 문서는 프로젝트 초기 세팅부터 실행까지의 모든 과정과 각 명령어·설정값의 의미를 기록합니다.

---

## 1. 개발 환경
- **OS:** Windows
- **Editor:** VS Code
- **Python:** 3.14.10
- **Database:** PostgreSQL (pgAdmin 4)
- **Version Control:** Git (2.56.1) / GitHub (`https://github.com/kangbj1026/python_web.git`)

---

## 2. 초기 세팅 및 설치 순서

### ① GitHub 저장소 생성 및 로컬 복제 (Clone)
원격 저장소(GitHub)를 먼저 생성한 뒤 내 PC로 내려받으면, 원격 경로(`origin`)와 기본 브랜치(`main`) 연결이 자동으로 설정됩니다.

```powershell
# 1. 프로젝트를 모아둘 상위 작업 폴더로 이동
cd E:\project\python

# 2. GitHub에 만든 원격 저장소를 내 PC로 복제 (현재 경로 아래에 python_web 폴더 자동 생성)
git clone [https://github.com/kangbj1026/python_web.git](https://github.com/kangbj1026/python_web.git)
``` 

## 3. github 브랜치 추가
git checkout -b feature/init-test

---

## 4. 프로젝트 폴더 구조 및 역할 분리 (아키텍처)

Java의 `config`, `controller`, `service`, `repository`처럼 기능과 책임을 폴더·파일 단위로 나누어, 혼자 개발할 때뿐만 아니라 팀원들도 각 파일의 역할을 한눈에 파악하고 유지보수하기 쉽게 구성합니다.

```text
python_web/
├── .venv/                  # 파이썬 가상환경 (Git 제외)
├── .env                    # 로컬 환경 변수 (DB 비밀번호, 비밀키 등 / Git 제외)
├── .env.example            # 팀원 공유용 환경 변수 양식 (실제 비밀값 대신 예시 값만 기재)
├── .gitignore              # Git에서 제외할 파일/폴더 목록 (프로젝트 루트 기준)
├── requirements.txt        # 설치한 파이썬 패키지 목록 (팀원 환경 세팅용)
├── README.md               # 프로젝트 세팅 및 구조 기록 문서
├── app.py                  # 앱 생성 및 서버 실행 진입점 (Java의 Application 메인 클래스 역할)
├── config.py               # 환경 변수 및 앱 설정값 관리 (Java의 설정 클래스 역할)
├── db/
│   ├── __init__.py         # db 폴더를 파이썬 패키지로 인식하게 하는 초기화 파일
│   └── connection.py       # PostgreSQL 연결 함수 관리 (DB 접속 로직 중앙화)
├── routes/
│   ├── __init__.py         # routes 폴더를 파이썬 패키지로 인식하게 하는 초기화 파일
│   └── main_routes.py      # URL 경로(/, /db-test 등) 및 요청/응답 처리 (Java의 Controller 역할)
└── templates/
    └── index.html          # 브라우저에 렌더링할 HTML 화면 파일