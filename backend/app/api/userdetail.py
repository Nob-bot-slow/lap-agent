from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.common.response import Response
from backend.app.dependencies.auth import get_current_user, get_current_admin
from backend.app.database import get_db

from backend.app.models.user import User
from backend.app.schemas.user import UserResponse, UserUpdateRequest, PasswordUpdateRequest, UserCreateRequest
from backend.app.services import user_service
from backend.app.services.user_service import get_user_info

router = APIRouter(prefix="/userdetail", tags=['用户信息'])


@router.get("/me")
def get_user_info(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息"""
    return Response.success(data=user_service.get_user_info(current_user))


@router.put("/me")
def update_user_info(data: UserUpdateRequest, current_user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    """更新当前用户信息"""
    res = user_service.update_user_info(db, current_user, data)
    return Response.success(data=res)


@router.put("/password")
def update_password(data: PasswordUpdateRequest, current_user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    """更新当前用户密码"""
    res = user_service.update_password(db, current_user, data)
    return Response.success()


@router.get("/list")
def get_user_list(page: int = 1, page_size: int = 10, keywords: str | None = None,
                  current_admin: User = Depends(get_current_admin),
                  db: Session = Depends(get_db)):
    res = user_service.get_user_page(db, page, page_size, keywords)
    return Response.success(data=res)


@router.post("")
def create_user(data: UserCreateRequest,
                current_user: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """新增用户"""

    res = user_service.create_user(db, data)
    return Response.success(data=res)


@router.put("/{user_id}")
def update_user(user_id: int,
                data: UserUpdateRequest,
                current_user: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """更新用户信息"""
    res = user_service.update_user(db, user_id, data)
    return Response.success(data=res)


@router.delete("/{user_id}")
def delete_user(user_id: int,
                current_user: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """删除用户"""
    res = user_service.delete_user(db, user_id,current_user)
    return Response.success(data=res)


