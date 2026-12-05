from backend.config import Config  # 환경 변수 설정값이 담긴 Config 클래스 불러오기
import psycopg  # PostgreSQL 데이터베이스에 접속하기 위한 드라이버


def get_db_connection():
  """
    PostgreSQL 데이터베이스 연결 객체(Connection)를 생성해 반환하는 함수.
    사용할 때는 가급적 `with get_db_connection() as conn:` 형태로 써서
    작업 종료 후 연결이 깔끔하게 닫히도록 하는 것이 좋습니다.
    """
  # Config에서 읽어온 DB 접속 주소 확인
  database_url = Config.DATABASE_URL

  # .env에 DATABASE_URL이 빠져 있거나 비어 있으면 명확한 예외 발생
  if not database_url:
    raise RuntimeError(
        "DATABASE_URL이 설정되지 않았습니다. .env 파일을 확인해 주세요."
    )

  # 접속 문자열을 이용해 PostgreSQL 서버와 연결하고 커넥션 객체 반환
  print(f"Connecting to PostgreSQL database at: {database_url}")  # 접속 시도 로그
  return psycopg.connect(database_url) 