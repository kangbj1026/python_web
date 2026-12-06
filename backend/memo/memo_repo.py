from typing import List, Optional
from backend.db.connection import get_db_connection  # 'db.connection' -> 'backend.db.connection'으로 수정
from backend.models.memo import Memo


class MemoRepository:
  """memos 테이블에 대한 SQL 입출력을 담당하는 저장소 클래스"""

  def find_all(self) -> List[Memo]:
    """전체 메모를 최신순으로 조회"""
    sql = """
            SELECT id, title, content, created_at, updated_at
            FROM memos
            ORDER BY id DESC;
        """
    with get_db_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(sql)
        rows = cur.fetchall()

    return [
        Memo(
            id=row[0],
            title=row[1],
            content=row[2],
            created_at=row[3],
            updated_at=row[4],
        )
        for row in rows
    ]

  def find_by_id(self, memo_id: int) -> Optional[Memo]:
    """ID로 메모 한 건 조회"""
    sql = """
            SELECT id, title, content, created_at, updated_at
            FROM memos
            WHERE id = %s;
        """
    with get_db_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(sql, (memo_id,))
        row = cur.fetchone()

    if not row:
      return None

    return Memo(
        id=row[0],
        title=row[1],
        content=row[2],
        created_at=row[3],
        updated_at=row[4],
    )

  def save(self, title: str, content: str) -> Memo:
    """새 메모를 저장하고 생성된 레코드를 반환"""
    sql = """
            INSERT INTO memos (title, content)
            VALUES (%s, %s)
            RETURNING id, title, content, created_at, updated_at;
        """
    with get_db_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(sql, (title, content))
        row = cur.fetchone()
      conn.commit()

    return Memo(
        id=row[0],
        title=row[1],
        content=row[2],
        created_at=row[3],
        updated_at=row[4],
    )

  def update(self, memo_id: int, title: str, content: str) -> Optional[Memo]:
    """기존 메모의 제목과 본문을 수정"""
    sql = """
            UPDATE memos
            SET title = %s,
                content = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING id, title, content, created_at, updated_at;
        """
    with get_db_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(sql, (title, content, memo_id))
        row = cur.fetchone()
      conn.commit()

    if not row:
      return None

    return Memo(
        id=row[0],
        title=row[1],
        content=row[2],
        created_at=row[3],
        updated_at=row[4],
    )

  def delete(self, memo_id: int) -> bool:
    """ID에 해당하는 메모 삭제 (삭제 성공 시 True 반환)"""
    sql = "DELETE FROM memos WHERE id = %s;"
    with get_db_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(sql, (memo_id,))
        deleted_count = cur.rowcount
      conn.commit()

    return deleted_count > 0