import os  # 운영체제 환경 변수를 읽기 위한 표준 라이브러리
from dotenv import load_dotenv  # .env 파일 내용을 환경 변수로 불러오는 함수

# 프로젝트 루트의 .env 파일을 읽어 환경 변수(os.environ)에 등록
load_dotenv()


class Config:
  """애플리케이션 전반에서 사용할 설정값을 모아둔 클래스"""

  # PostgreSQL 연결 문자열 (.env에 없으면 None 반환)
  DATABASE_URL = os.getenv("DATABASE_URL")

  # 세션·쿠키 서명 등에 쓰이는 비밀 키 (.env에 값이 없으면 기본 개발용 문자열 사용)
  SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-for-local")