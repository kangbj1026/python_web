from backend.config import Config
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, create_engine, func
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


class Category(Base):
  __tablename__ = "categories"

  id = Column(Integer, primary_key=True)
  name = Column(String(50), nullable=False)
  icon = Column(String(20), nullable=False, default="📦")
  sort_order = Column(Integer, nullable=False, default=0)
  is_active = Column(Boolean, nullable=False, default=True)

  products = relationship("Product", back_populates="category")


class Video(Base):
  __tablename__ = "videos"

  id = Column(Integer, primary_key=True)
  title = Column(String(120), nullable=False)
  subtitle = Column(String(255), nullable=False, default="")
  duration = Column(String(20), nullable=False, default="01:00")
  badge = Column(String(30), nullable=False, default="VIDEO")
  is_main = Column(Boolean, nullable=False, default=False)
  sort_order = Column(Integer, nullable=False, default=0)


class Product(Base):
  __tablename__ = "products"

  id = Column(Integer, primary_key=True)
  category_id = Column(
      Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True
  )
  name = Column(String(120), nullable=False)
  description = Column(String(255), nullable=False, default="")
  price = Column(Integer, nullable=False)
  original_price = Column(Integer, nullable=True)
  discount_rate = Column(Integer, nullable=True)
  badge = Column(String(30), nullable=False, default="NEW")
  is_new = Column(Boolean, nullable=False, default=False)
  is_recommended = Column(Boolean, nullable=False, default=False)
  card_color = Column(String(20), nullable=False, default="#f1f5f9")
  created_at = Column(DateTime)

  category = relationship("Category", back_populates="products")


class MainJPARepository:
  """SQLAlchemy ORM(JPA 스타일)으로 메인 화면 데이터를 조회하는 레포지토리"""

  def __init__(self, database_url: str | None = None):
    db_url = database_url or Config.DATABASE_URL
    self.engine = create_engine(db_url, future=True)
    self.SessionLocal = sessionmaker(
        bind=self.engine, autoflush=False, autocommit=False, future=True
    )

  def get_categories_with_count(self) -> list[dict]:
    with self.SessionLocal() as session:
      rows = (
          session.query(
              Category.id,
              Category.name,
              Category.icon,
              Category.sort_order,
              func.count(Product.id).label("product_count"),
          )
          .outerjoin(Product, Product.category_id == Category.id)
          .filter(Category.is_active.is_(True))
          .group_by(
              Category.id, Category.name, Category.icon, Category.sort_order
          )
          .order_by(Category.sort_order.asc(), Category.id.asc())
          .all()
      )

    return [
        {
            "id": row.id,
            "name": row.name,
            "icon": row.icon,
            "sort_order": row.sort_order,
            "count": row.product_count,
        }
        for row in rows
    ]

  def get_videos(self) -> list[dict]:
    with self.SessionLocal() as session:
      rows = (
          session.query(Video)
          .order_by(Video.is_main.desc(), Video.sort_order.asc(), Video.id.asc())
          .all()
      )

    return [
        {
            "id": v.id,
            "title": v.title,
            "subtitle": v.subtitle,
            "duration": v.duration,
            "badge": v.badge,
            "is_main": v.is_main,
            "sort_order": v.sort_order,
        }
        for v in rows
    ]

  def get_new_products(self, limit: int = 4) -> list[dict]:
    with self.SessionLocal() as session:
      rows = (
          session.query(Product)
          .filter(Product.is_new.is_(True))
          .order_by(Product.created_at.desc(), Product.id.desc())
          .limit(limit)
          .all()
      )
      return self._map_products(rows)

  def get_recommended_products(self, limit: int = 4) -> list[dict]:
    with self.SessionLocal() as session:
      rows = (
          session.query(Product)
          .filter(Product.is_recommended.is_(True))
          .order_by(Product.id.asc())
          .limit(limit)
          .all()
      )
      return self._map_products(rows)

  def _map_products(self, rows: list[Product]) -> list[dict]:
    return [
        {
            "id": p.id,
            "name": p.name,
            "desc": p.description,
            "price": p.price,
            "original_price": p.original_price,
            "discount_rate": p.discount_rate,
            "badge": p.badge,
            "color": p.card_color or "#f1f5f9",
        }
        for p in rows
    ]