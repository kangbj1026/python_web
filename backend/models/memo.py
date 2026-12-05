from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Memo:
  """메모 한 건의 데이터를 표현하는 모델 클래스"""

  title: str
  content: str
  id: Optional[int] = None
  created_at: Optional[datetime] = None
  updated_at: Optional[datetime] = None