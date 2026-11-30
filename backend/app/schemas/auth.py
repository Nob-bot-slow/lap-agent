from pydantic import BaseModel

from backend.app.schemas.user import UserResponse


#前端请求数据
class LoginRequest(BaseModel):
    username:str
    password:str

class LoginResponse(BaseModel):
    token : str
    user: UserResponse


class RegisterRequest(BaseModel):
    username:str
    password:str
    name: str | None = None


