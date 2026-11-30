from sqlalchemy.orm import Session

from backend.app.common.exceptions import BusinessException
from backend.app.models.user import User
from backend.app.schemas.user import UserResponse
from backend.app.utils.jwt import create_access_token
from backend.app.utils.password import verify_password, hash_password

from backend.app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest


def login(db:Session, data: LoginRequest):
    # 查询数据库
    user = db.query(User).filter(User.username == data.username).first()

    # 判断账号和密码是否正确
    if not user or not verify_password(data.password, user.password):
        raise BusinessException(message="账号或密码错误")
    # 账号状态
    if user.status != 1:
        raise BusinessException(message="账号已禁用")
    # 创建token
    token = create_access_token(user_id=user.id)
    return LoginResponse(token=token, user=UserResponse.model_validate(user))


def register(db:Session, data: RegisterRequest):
    user = db.query(User).filter(User.username == data.username).first()
    if user:
        raise BusinessException(message="账号已存在")

    user_model = User(username=data.username, password=hash_password(data.password), name=data.name or data.username, role="student", status=1)
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
