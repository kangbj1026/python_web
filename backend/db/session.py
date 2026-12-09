import os  # 파일 경로 결합 및 디렉터리 생성을 위해 os 모듈을 불러옵니다.
from backend.config import Config  # 앱 설정(DATABASE_URL 등)을 불러옵니다.
from sqlalchemy import create_engine  # DB 연결 엔진 생성 함수를 불러옵니다.
from sqlalchemy.orm import declarative_base, sessionmaker  # ORM 베이스 클래스와 세션 팩토리 생성기를 불러옵니다.

from pathlib import Path  # 프로젝트 루트 및 정적 폴더 경로 계산을 위해 Path를 불러옵니다.
from uuid import uuid4  # 파일명 충돌 방지를 위해 고유 식별자 생성기를 불러옵니다.
from werkzeug.datastructures import FileStorage  # Flask/Werkzeug 업로드 파일 타입 힌트용 클래스를 불러옵니다.
from werkzeug.utils import secure_filename  # 위험한 경로 문자를 제거해 안전한 파일명을 만드는 함수를 불러옵니다.

engine = create_engine(
	Config.DATABASE_URL, future=True
)  # 설정된 DB 주소로 SQLAlchemy 2.0 스타일 엔진을 만듭니다.

SessionLocal = sessionmaker(  # DB 세션을 찍어내는 팩토리를 만듭니다.
	bind=engine,  # 위에서 만든 엔진에 세션을 연결합니다.
	autoflush=False,  # 쿼리 실행 전 자동 flush를 꺼서 의도치 않은 반영을 막습니다.
	autocommit=False,  # 명시적으로 commit/context 종료를 관리하도록 설정합니다.
	future=True,  # SQLAlchemy 2.0 동작 모드를 사용합니다.
	expire_on_commit=False, # 커밋 후에도 객체 속성이 만료되지 않게 합니다.
)

Base = (
	declarative_base()
)  # 모든 ORM 모델 클래스가 상속받을 기본 메타데이터 클래스를 만듭니다.

def format_price(value: int | float | str | None) -> str:  # 모든 화면에서 공통으로 쓸 가격 포맷 함수입니다.
	if value is None or value == "":  # 값이 비어 있거나 None이면 빈 문자열을 반환합니다.
		return ""  # 화면에 'None원'이 출력되는 것을 막습니다.
	if isinstance(value, str):  # 문자열로 전달된 경우 먼저 정리합니다.
		cleaned = value.strip()  # 앞뒤 공백을 제거합니다.
		if cleaned.endswith("원"):  # 이미 '원' 단위가 붙어 있으면 그대로 반환합니다.
			return cleaned  # '원원'처럼 중복으로 붙는 것을 방지합니다.
		digits_only = cleaned.replace(",", "")  # 쉼표가 섞인 숫자 문자열에서 쉼표를 제거합니다.
		if digits_only.isdigit():  # 순수 정수 문자열이면 정수로 변환합니다.
			return f"{int(digits_only):,}원"  # 천 단위 콤마와 '원'을 붙여 반환합니다.
		return cleaned  # 숫자가 아닌 문자열(예: '가격문의')은 그대로 반환합니다.
	return f"{int(value):,}원"  # int나 float 숫자 타입은 정수로 변환 후 '10,000원' 형태로 반환합니다.

def serialize_product( product ) -> dict:  # Product 모델을 모든 화면 공통 딕셔너리 형태로 변환하는 공용 함수입니다.
	return {  # 메인·카테고리·전체상품·상세 화면이 같은 키와 포맷을 쓰도록 통일합니다.
		"id": product.id,  # 상품 고유 ID입니다.
		"category_id": getattr( product, "category_id", None ),  # 소속 카테고리 ID입니다.
		"name": product.name,  # 상품명입니다.
		"desc": getattr( product, "desc", None ) or getattr( product, "description", "" ),  # desc 또는 description 필드 중 있는 값을 꺼냅니다.
		"image_url": getattr( product, "image_url", None ),  # 상품 이미지 경로 또는 URL을 전달합니다.
		"price": format_price( product.price ),  # 공용 포맷 함수로 판매가를 '10,000원' 형태로 맞춥니다.
		"original_price": format_price( getattr( product, "original_price", None ) ),  # 정가도 같은 포맷 규칙을 적용합니다.
		"discount": getattr( product, "discount", None ) or getattr( product, "discount_rate", None ),  # 기존 discount 키 호환용 값을 전달합니다.
		"discount_rate": getattr( product, "discount_rate", None ),  # 템플릿에서 참조하는 할인율 숫자를 전달합니다.
		"badge": getattr( product, "badge", None ),  # 배지 텍스트를 전달합니다.
		"hit_count": int( getattr( product, "hit_count", 0 ) or 0 ),  # 상품 상세 조회(hit) 누적 수를 정수로 전달합니다.
		"recommend_count": int( getattr( product, "recommend_count", 0 ) or 0 ),  # 회원 추천 누적 수를 정수로 전달합니다.
		"is_new": bool( getattr( product, "is_new", False ) ),  # 메인 화면 신상품 섹션 필터링용 불리언 플래그입니다.
		"is_recommended": bool( getattr( product, "is_recommended", False ) ),  # 메인 화면 추천 상품 섹션 필터링용 불리언 플래그입니다.
		"color": getattr( product, "card_color", "#f3f4f6" ),  # 썸네일 배경색(없으면 기본 연회색)을 지정합니다.
	}

DEFAULT_IMAGE_EXTENSIONS: set[ str ] = { "png", "jpg", "jpeg", "gif", "webp" }  # 기본 허용 이미지 확장자 목록입니다.
DEFAULT_MAX_UPLOAD_BYTES: int = 500 * 1024 * 1024  # 기본 최대 업로드 용량(500MB)을 바이트 단위로 정의합니다.


def _get_static_root_dir() -> Path:  # 프로젝트의 정적 파일 루트 디렉터리(frontend/static)를 반환합니다.
	project_root = Path( __file__ ).resolve().parents[ 2 ]  # backend/db/session.py 기준 프로젝트 최상위 경로를 계산합니다.
	return project_root / "frontend" / "static"  # Flask static_folder인 frontend/static 경로를 반환합니다.


def save_uploaded_file(  # 모든 파일 업로드를 중앙에서 검증하고 저장하는 공용 함수입니다.
		file_storage: FileStorage | None,  # 업로드된 파일 객체입니다.
		subfolder: str,  # static 하위 저장 폴더명(예: "images/products" 또는 "files/docs")입니다.
		allowed_extensions: set[ str ] = DEFAULT_IMAGE_EXTENSIONS,  # 허용할 소문자 확장자 집합입니다.
		max_bytes: int = DEFAULT_MAX_UPLOAD_BYTES,  # 허용 최대 파일 크기(바이트)입니다.
	) -> str | None:  # 저장 성공 시 '/static/...' 웹 접근 경로를, 파일 미선택 시 None을 반환합니다.
	if not file_storage or not file_storage.filename:  # 파일 객체가 없거나 파일명이 비어 있으면 업로드를 건너뜁니다.
		return None

	safe_name = secure_filename( file_storage.filename )  # 경로 조작(../) 등을 막기 위해 파일명을 정제합니다.
	if not safe_name or "." not in safe_name:  # 확장자가 없거나 정제 후 이름이 비면 예외를 발생시킵니다.
		raise ValueError( "유효한 파일명과 확장자가 필요합니다." )

	ext = safe_name.rsplit( ".", 1 )[ 1 ].lower()  # 마지막 점(.) 뒤 문자열을 소문자 확장자로 추출합니다.
	normalized_exts = { e.lower().lstrip( "." ) for e in allowed_extensions }  # 허용 확장자 목록을 소문자 형태로 정규화합니다.
	if ext not in normalized_exts:  # 허용되지 않은 확장자면 업로드 경로 규칙에 따라 차단합니다.
		allowed_text = ", ".join( sorted( normalized_exts ) )  # 안내용 허용 확장자 문자열을 만듭니다.
		raise ValueError( f"허용되지 않은 파일 형식입니다. 허용 확장자: { allowed_text }" )

	stream = file_storage.stream  # 파일 크기 측정을 위해 내부 스트림을 가져옵니다.
	current_pos = stream.tell()  # 현재 스트림 읽기 위치를 저장합니다.
	stream.seek( 0, os.SEEK_END )  # 스트림 끝으로 이동해 전체 바이트 길이를 확인합니다.
	file_size = stream.tell()  # 실제 파일 크기(바이트)를 구합니다.
	stream.seek( current_pos )  # 저장을 위해 스트림 포인터를 원래 위치로 되돌립니다.

	if file_size <= 0:  # 빈 파일(0바이트)인 경우 예외를 발생시킵니다.
		raise ValueError( "빈 파일은 업로드할 수 없습니다." )
	if file_size > max_bytes:  # 최대 허용 용량(기본 500MB)을 초과하면 저장하지 않고 차단합니다.
		max_mb = max_bytes // ( 1024 * 1024 )  # 안내 메시지용 MB 단위를 계산합니다.
		raise ValueError( f"파일 용량이 너무 큽니다. 최대 { max_mb }MB까지 업로드할 수 있습니다." )

	clean_subfolder = subfolder.strip().strip( "/" )  # 앞뒤 슬래시를 제거해 하위 폴더 경로를 정리합니다.
	target_dir = _get_static_root_dir() / clean_subfolder  # 실제 파일을 저장할 디스크 디렉터리 경로를 만듭니다.
	target_dir.mkdir( parents=True, exist_ok=True )  # 저장 폴더가 없으면 부모 폴더까지 포함해 생성합니다.

	unique_filename = f"{ uuid4().hex }.{ ext }"  # 원본 파일명 충돌과 특수문자 문제를 피하기 위해 고유 파일명을 생성합니다.
	target_path = target_dir / unique_filename  # 최종 저장 파일 경로를 구성합니다.
	file_storage.save( str( target_path ) )  # 디스크에 파일을 저장합니다.

	return f"/static/{ clean_subfolder }/{ unique_filename }"  # 브라우저 및 템플릿에서 바로 쓸 수 있는 정적 URL 경로를 반환합니다.`