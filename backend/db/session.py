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

def serialize_product(product) -> dict:  # Product 모델을 모든 화면 공통 딕셔너리 형태로 변환하는 공용 함수입니다.
    return {  # 메인·카테고리·전체상품·상세 화면이 같은 키와 포맷을 쓰도록 통일합니다.
        "id": product.id,  # 상품 고유 ID입니다.
        "name": product.name,  # 상품명입니다.
        "desc": getattr(product, "desc", None) or getattr(product, "description", ""),  # desc 또는 description 필드 중 있는 값을 꺼냅니다.
        "price": format_price(product.price),  # 공용 포맷 함수로 판매가를 '10,000원' 형태로 맞춥니다.
        "original_price": format_price(getattr(product, "original_price", None)),  # 정가도 같은 포맷 규칙을 적용합니다.
        "discount": getattr(product, "discount", None),  # 할인 정보를 전달합니다.
        "badge": getattr(product, "badge", None),  # 배지 텍스트를 전달합니다.
        "color": getattr(product, "card_color", "#f3f4f6"),  # 썸네일 배경색(없으면 기본 연회색)을 지정합니다.
    }