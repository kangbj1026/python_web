from backend.config import Config
import psycopg


class MainRepository:
  """메인 쇼핑몰 화면(카테고리, 영상, 상품) 데이터 조회 레포지토리"""

  def _get_connection(self):
    return psycopg.connect(Config.DATABASE_URL)

  def get_categories_with_count(self) -> list[dict]:
    """활성화된 카테고리와 연결된 상품 수를 조회"""
    query = """
            SELECT
                c.id,
                c.name,
                c.icon,
                c.sort_order,
                COUNT(p.id) AS product_count
            FROM categories c
            LEFT JOIN products p ON p.category_id = c.id
            WHERE c.is_active = TRUE
            GROUP BY c.id, c.name, c.icon, c.sort_order
            ORDER BY c.sort_order ASC, c.id ASC
        """
    with self._get_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(query)
        rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "name": row[1],
            "icon": row[2],
            "sort_order": row[3],
            "count": row[4],
        }
        for row in rows
    ]

  def get_videos(self) -> list[dict]:
    """메인 화면에 노출할 영상 목록을 조회 (메인 영상 우선 정렬)"""
    query = """
            SELECT
                id,
                title,
                subtitle,
                duration,
                badge,
                is_main,
                sort_order
            FROM videos
            ORDER BY is_main DESC, sort_order ASC, id ASC
        """
    with self._get_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(query)
        rows = cur.fetchall()

    return [
        {
            "id": row[0],
            "title": row[1],
            "subtitle": row[2],
            "duration": row[3],
            "badge": row[4],
            "is_main": row[5],
            "sort_order": row[6],
        }
        for row in rows
    ]

  def get_new_products(self, limit: int = 4) -> list[dict]:
    """최신 상품(is_new = TRUE) 조회"""
    query = """
            SELECT
                id,
                name,
                description,
                price,
                original_price,
                discount_rate,
                badge,
                card_color
            FROM products
            WHERE is_new = TRUE
            ORDER BY created_at DESC, id DESC
            LIMIT %s
        """
    with self._get_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(query, (limit,))
        rows = cur.fetchall()

    return self._map_products(rows)

  def get_recommended_products(self, limit: int = 4) -> list[dict]:
    """추천 상품(is_recommended = TRUE) 조회"""
    query = """
            SELECT
                id,
                name,
                description,
                price,
                original_price,
                discount_rate,
                badge,
                card_color
            FROM products
            WHERE is_recommended = TRUE
            ORDER BY id ASC
            LIMIT %s
        """
    with self._get_connection() as conn:
      with conn.cursor() as cur:
        cur.execute(query, (limit,))
        rows = cur.fetchall()

    return self._map_products(rows)

  def _map_products(self, rows: list) -> list[dict]:
    return [
        {
            "id": row[0],
            "name": row[1],
            "desc": row[2],
            "price": row[3],
            "original_price": row[4],
            "discount_rate": row[5],
            "badge": row[6],
            "color": row[7] or "#f1f5f9",
        }
        for row in rows
    ]