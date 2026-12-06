from backend.main.main_JPA_repositories import (
    MainJPARepository,
)  # 메인 화면 데이터 조회용 레포지토리를 불러옵니다.


class MainService:  # 메인 화면('/')에 필요한 데이터를 가공해 제공하는 서비스 클래스입니다.

  def __init__(
      self, repository: MainJPARepository | None = None
  ):  # 레포지토리를 주입받거나 기본 인스턴스를 생성합니다.
    self.repository = (
        repository or MainJPARepository()
    )  # 인스턴스 변수에 레포지토리를 저장합니다.

  def get_categories(
      self,
  ) -> list[dict]:  # 메인 화면 카테고리 목록을 조회해 반환합니다.
    return (
        self.repository.get_categories_with_count()
    )  # 레포지토리의 카테고리+상품수 조회 메서드를 호출합니다.

  def get_videos(self) -> list[dict]:  # 메인 화면 영상/룩북 목록을 조회해 반환합니다.
    return (
        self.repository.get_videos()
    )  # 레포지토리의 영상 목록 조회 메서드를 호출합니다.

  def get_new_products(
      self, limit: int = 4
  ) -> list[dict]:  # 메인 화면 신상품 목록을 조회해 반환합니다.
    return self.repository.get_new_products(
        limit=limit
    )  # 지정된 개수만큼 신상품을 조회합니다.

  def get_recommended_products(
      self, limit: int = 4
  ) -> list[dict]:  # 메인 화면 추천 상품 목록을 조회해 반환합니다.
    return self.repository.get_recommended_products(
        limit=limit
    )  # 지정된 개수만큼 추천 상품을 조회합니다.