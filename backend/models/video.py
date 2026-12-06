from backend.db.session import Base  # 공용 ORM Base 클래스를 불러옵니다.
from sqlalchemy import Boolean, Column, Integer, String  # 필요한 컬럼 타입을 불러옵니다.


class Video(Base):  # videos 테이블을 표현하는 ORM 모델 클래스입니다.
  __tablename__ = "videos"  # 실제 DB 테이블 이름을 지정합니다.

  id = Column(Integer, primary_key=True)  # 영상 고유 번호(기본 키) 컬럼입니다.
  title = Column(
      String(120), nullable=False
  )  # 영상 제목(최대 120자, 필수) 컬럼입니다.
  subtitle = Column(
      String(255), nullable=False, default=""
  )  # 영상 부제목/설명(기본값 빈 문자열) 컬럼입니다.
  duration = Column(
      String(20), nullable=False, default="01:00"
  )  # 재생 시간 표기 문자열(기본값 '01:00') 컬럼입니다.
  badge = Column(
      String(30), nullable=False, default="VIDEO"
  )  # 영상 배지 문구(기본값 'VIDEO') 컬럼입니다.
  is_main = Column(
      Boolean, nullable=False, default=False
  )  # 메인 대표 영상 여부 컬럼입니다.
  sort_order = Column(
      Integer, nullable=False, default=0
  )  # 목록 정렬 순서 컬럼입니다.