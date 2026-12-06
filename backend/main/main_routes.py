from backend.db.connection import get_db_connection  # 우리가 만든 PostgreSQL 연결 함수 불러오기
from backend.main.main_service import MainService
from flask import Blueprint, render_template, request # 라우트 묶음(Blueprint)과 HTML 렌더링 함수

# "main"이라는 이름의 블루프린트 생성 (다른 기능 추가 시 auth_bp, board_bp 등으로 확장 가능)
main_bp = Blueprint("main", __name__)

main_service = MainService()

@main_bp.route("/")  # 메인 홈 경로('/')를 등록합니다.
def index():  # 메인 페이지를 렌더링하는 뷰 함수입니다.
  categories = (
      main_service.get_categories()
  )  # 기존 MainService의 카테고리 조회 메서드를 호출합니다(이름이 다르면 기존 메서드명으로 맞추세요).
  videos = (
      main_service.get_videos()
  )  # 기존 MainService의 영상 목록 조회 메서드를 호출합니다.
  new_products = (
      main_service.get_new_products()
  )  # 기존 MainService의 신상품 조회 메서드를 호출합니다.
  recommended_products = (
      main_service.get_recommended_products()
  )  # 기존 MainService의 추천 상품 조회 메서드를 호출합니다.
  return render_template(  # index.html에 필요한 데이터를 전달해 렌더링합니다.
      "index.html",  # 렌더링할 메인 템플릿 파일명입니다.
      categories=categories,  # 카테고리 목록 데이터입니다.
      videos=videos,  # 영상 목록 데이터입니다.
      new_products=new_products,  # 신상품 목록 데이터입니다.
      recommended_products=recommended_products,  # 추천 상품 목록 데이터입니다.
  )