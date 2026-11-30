from fastapi import APIRouter, Depends
from backend.app.common.exceptions import BusinessException
from backend.app.common.response import Response
from backend.app.schemas.user import UserResponse
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.schemas.auth import LoginRequest, LoginResponse, RegisterRequest
from sqlalchemy.orm import Session

from backend.app.services import auth_service
from backend.app.utils.password import verify_password
from backend.app.utils.jwt import create_access_token

router = APIRouter(prefix="/auth", tags=['权限认证'])


@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    "登录api"
    result  = auth_service.login(db,data)
    # 返回信息
    return Response.success(message="登录成功", data=result)


@router.post("/register")
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    "注册api"
    result  = auth_service.register(db,data)
    # 返回信息
    return Response.success(message="注册成功")
