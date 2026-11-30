from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import create_engine, DateTime
from backend.app.config import settings
from datetime import datetime

engine = create_engine(
    settings.DATABASE_URL
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
)  # 数据库session会话链接工厂


def get_db():
    db = SessionLocal()
    try:
        yield db

    finally:
        db.close()


class Base(DeclarativeBase):
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, comment="主键ID", sort_order=-1)
    create_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    update_time: Mapped[datetime] = mapped_column(DateTime, onupdate=datetime.now, default=datetime.now,
                                                  comment="更新时间")
