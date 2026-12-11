from backend.models.category import Category  # Category 모델 클래스를 패키지로 노출합니다.
from backend.models.product import Product, ProductRecommendation  # Product 및 회원 추천 이력 모델 클래스를 패키지로 노출합니다.
from backend.models.video import Video  # Video 모델 클래스를 패키지로 노출합니다.
from backend.models import cart

__all__ = [  # 'from backend.models import *' 시 공개할 이름 목록입니다.
    "Category",  # 카테고리 모델 이름입니다.
    "Product",  # 상품 모델 이름입니다.
    "ProductRecommendation",  # 회원 상품 추천 이력 모델 이름입니다.
    "Video",  # 영상 모델 이름입니다.
    "cart"
]