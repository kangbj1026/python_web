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

