from sqlalchemy.orm import Mapped,mapped_column
from backend.app.database import Base
from sqlalchemy import String


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"comment":"用户信息表"}

    username: Mapped[str] = mapped_column(String(50),comment="账号",nullable=False)
    password: Mapped[str] = mapped_column(String(255),comment="密码",nullable=False)
    name: Mapped[str] = mapped_column(String(50),comment="名称",nullable=False)
    role: Mapped[str] = mapped_column(String(50),comment="角色：管理员/用户",nullable=False)
    email: Mapped[str | None] = mapped_column(String(50),comment="邮箱",nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50),comment="手机",nullable=True)
    avatar: Mapped[str | None] = mapped_column(String(50),comment="头像",nullable=True)
    status: Mapped[int] = mapped_column(default=1,comment="状态：正常1/禁用0",nullable=True)


