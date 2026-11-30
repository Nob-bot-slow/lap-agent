from operator import or_

from jwt.utils import raw_to_der_signature
from sqlalchemy.orm import Session

from backend.app.common.exceptions import BusinessException
from backend.app.common.response import PageResponse
from backend.app.models.user import User
from backend.app.schemas.user import UserResponse, UserUpdateRequest, PasswordUpdateRequest, UserCreateRequest
from backend.app.utils.password import verify_password, hash_password


def get_user_info(user: User) -> UserResponse:
    return UserResponse.model_validate(user)

def update_user_info(db: Session, user: User, data: UserUpdateRequest):
    user_dict= data.model_dump(exclude_none=True,exclude={"role","status"}) #pydantic对象转换为字典
    for filed,value in user_dict.items():
        setattr(user,filed,value)#将字典中的键值对设置到user对象中
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def update_password(db: Session, user: User, data: PasswordUpdateRequest):
    """修改密码的逻辑"""
    if not verify_password(data.old_password,user.password):
        raise BusinessException(message="旧密码错误")
    if data.old_password == data.new_password:
        raise BusinessException(message="新密码不能与旧密码相同")
    user.password = hash_password(data.new_password)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)

def get_user_page(
        db: Session,
        page: int,
        page_size: int,
        keywords: str | None=None
):
    """分页模糊查询"""
    query = db.query(User)
    if keywords:
        query = query.filter(or_(
            User.username.ilike(f"%{keywords}%"),
            User.name.ilike(f"%{keywords}%")
        ))
    total = query.count()
    items = (query.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size).all())
    return PageResponse(list=[UserResponse.model_validate(item) for item in items], total=total)

def create_user(db: Session, data: UserCreateRequest):
    """新增用户"""
    exist = db.query(User).filter(User.username == data.username).first()
    if exist:
        raise BusinessException(message="账号已存在")

    user = User(
        username=data.username,
        password=hash_password(data.password),
        name=data.name,
        email=data.email,
        phone=data.phone,
        avatar=data.avatar,
        role=data.role,
        status=data.status
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def update_user(db: Session, user_id: int,data: UserUpdateRequest):
    """更新用户信息"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise BusinessException(message="用户不存在")

    payload = data.model_dump(exclude_none=True)
    for filed, value in payload.items():
        setattr(user, filed, value)
    db.commit()
    db.refresh(user)
    return UserResponse.model_validate(user)


def delete_user(db: Session, user_id : int, current_user: User):
    """删除用户"""
    if user_id == current_user.id:
        raise BusinessException(message="不能删除正在登录的账号")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise BusinessException(message="用户不存在")
    db.delete(user)
    db.commit()