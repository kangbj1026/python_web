from typing import List
from backend.models.memo import Memo
from backend.repositories.memo_repo import MemoRepository


class MemoService:
  """메모 도메인의 검증 및 비즈니스 로직을 담당하는 서비스 클래스"""

  def __init__(self, repository: MemoRepository | None = None):
    # 외부에서 repository를 주입할 수 있게 두어 테스트나 확장에 유리하게 구성
    self.repository = repository or MemoRepository()

  def get_all_memos(self) -> List[Memo]:
    """전체 메모 목록 조회"""
    return self.repository.find_all()

  def get_memo(self, memo_id: int) -> Memo:
    """특정 ID의 메모 조회 (없으면 ValueError 발생)"""
    memo = self.repository.find_by_id(memo_id)
    if memo is None:
      raise ValueError(f"ID가 {memo_id}인 메모를 찾을 수 없습니다.")
    return memo

  def create_memo(self, title: str, content: str) -> Memo:
    """제목과 본문을 검증한 뒤 새 메모 저장"""
    clean_title = (title or "").strip()
    clean_content = (content or "").strip()

    if not clean_title:
      raise ValueError("메모 제목을 입력해 주세요.")
    if not clean_content:
      raise ValueError("메모 내용을 입력해 주세요.")
    if len(clean_title) > 120:
      raise ValueError("메모 제목은 120자 이내로 입력해 주세요.")

    return self.repository.save(clean_title, clean_content)

  def update_memo(self, memo_id: int, title: str, content: str) -> Memo:
    """제목과 본문을 검증한 뒤 기존 메모 수정"""
    clean_title = (title or "").strip()
    clean_content = (content or "").strip()

    if not clean_title:
      raise ValueError("수정할 메모 제목을 입력해 주세요.")
    if not clean_content:
      raise ValueError("수정할 메모 내용을 입력해 주세요.")
    if len(clean_title) > 120:
      raise ValueError("메모 제목은 120자 이내로 입력해 주세요.")

    updated = self.repository.update(memo_id, clean_title, clean_content)
    if updated is None:
      raise ValueError(f"ID가 {memo_id}인 메모를 찾을 수 없습니다.")
    return updated

  def delete_memo(self, memo_id: int) -> None:
    """메모 삭제 (대상 메모가 없으면 ValueError 발생)"""
    deleted = self.repository.delete(memo_id)
    if not deleted:
      raise ValueError(f"ID가 {memo_id}인 메모를 찾을 수 없습니다.")