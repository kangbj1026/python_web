from backend.config import Config  # 앱 설정(DATABASE_URL 등)을 불러옵니다.
from sqlalchemy import create_engine  # DB 연결 엔진 생성 함수를 불러옵니다.
from sqlalchemy.orm import declarative_base, sessionmaker  # ORM 베이스 클래스와 세션 팩토리 생성기를 불러옵니다.

engine = create_engine(
    Config.DATABASE_URL, future=True
)  # 설정된 DB 주소로 SQLAlchemy 2.0 스타일 엔진을 만듭니다.

SessionLocal = sessionmaker(  # DB 세션을 찍어내는 팩토리를 만듭니다.
    bind=engine,  # 위에서 만든 엔진에 세션을 연결합니다.
    autoflush=False,  # 쿼리 실행 전 자동 flush를 꺼서 의도치 않은 반영을 막습니다.
    autocommit=False,  # 명시적으로 commit/context 종료를 관리하도록 설정합니다.
    future=True,  # SQLAlchemy 2.0 동작 모드를 사용합니다.
)

Base = (
    declarative_base()
)  # 모든 ORM 모델 클래스가 상속받을 기본 메타데이터 클래스를 만듭니다.