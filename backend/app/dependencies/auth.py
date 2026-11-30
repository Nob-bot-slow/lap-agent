"""jwt验证"""
from fastapi import Depends, HTTPException,status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from backend.app.common.exceptions import BusinessException
from backend.app.database import get_db
from backend.app.models.user import User
from backend.app.utils.jwt import decode_access_token

oath2_scheme = oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")
def get_current_user(token: str= Depends(oath2_scheme),db:Session=Depends(get_db)) -> User  :
    """jwt token 鉴权合法性"""
    try:
      payload = decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="登录已失效，重新登录")
    #获取用户id
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="无效的登录凭证")

    user = db.query(User).filter(User.id ==user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="用户不存在")
    if user.status != 1 :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="用户被禁用")
    return user




def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    """判断角色是否为admin"""
    if current_user.role != "admin":
        raise BusinessException(message="无权限访问",code=403)

    return current_user