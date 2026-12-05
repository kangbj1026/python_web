from backend.db.connection import get_db_connection  # 우리가 만든 PostgreSQL 연결 함수 불러오기
from backend.services.main_service import MainService
from flask import Blueprint, render_template  # 라우트 묶음(Blueprint)과 HTML 렌더링 함수

# "main"이라는 이름의 블루프린트 생성 (다른 기능 추가 시 auth_bp, board_bp 등으로 확장 가능)
main_bp = Blueprint("main", __name__)


# @main_bp.route("/")  # 브라우저에서 기본 주소(/)로 접속했을 때 실행
# def index():
#   # templates/index.html 파일을 읽어 화면에 렌더링하고, 템플릿에 전달할 변수 값 지정
#   return render_template("index.html", project_name="python_web")
main_service = MainService()

@main_bp.route("/", methods=["GET"])
def home():
  """메인 쇼핑몰 화면 렌더링"""
  home_data = main_service.get_home_data()
  return render_template(
      "index.html",
      project_name="STORE Place",
      categories=home_data["categories"],
      videos=home_data["videos"],
      new_products=home_data["new_products"],
      recommended_products=home_data["recommended_products"],
  )

@main_bp.route("/categories", methods=["GET"])
def categories():
  """카테고리 전체 페이지 렌더링"""
  home_data = main_service.get_home_data()
  return render_template(
      "categories.html",
      project_name="STORE Place",
      categories=home_data["categories"],
  )

@main_bp.route("/db-test")  # 브라우저에서 /db-test로 접속했을 때 DB 연결 상태 확인
def db_test():
  try:
    # DB 커넥션을 열고, 작업이 끝나면 자동으로 닫히도록 with 문 사용
    with get_db_connection() as conn:
      # SQL 쿼리를 실행할 커서 생성
      with conn.cursor() as cur:
        cur.execute("SELECT version();")  # PostgreSQL 버전 조회 SQL 실행
        db_version = cur.fetchone()[0]  # 결과 행에서 첫 번째 값(버전 문자열) 꺼내기

    # 연결 성공 시 화면에 표시할 HTML 반환
    return (
        "<h2>PostgreSQL 연결 성공!</h2>"
        "<p>데이터베이스와 정상적으로 통신하고 있습니다.</p>"
        f"<pre>{db_version}</pre>"
        '<p><a href="/">메인 화면으로 돌아가기</a></p>'
    )
  except Exception as error:
    # 연결 실패 시 에러 내용을 화면에 출력하고 HTTP 500 상태 코드 반환
    return (
        "<h2>PostgreSQL 연결 실패</h2>"
        "<p>.env의 DATABASE_URL과 PostgreSQL 서비스 실행 상태를 확인해 주세요.</p>"
        f"<pre>{error}</pre>"
        '<p><a href="/">메인 화면으로 돌아가기</a></p>',
        500,
    )