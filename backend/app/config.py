from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    DATABASE_URL : str
    JWT_SECRET_KEY :str
    JWT_EXPIRE_HOURS : int=24
    JWT_ALGORITHM :str ="HS256"
    LLM_API_KEY :str
    LLM_MODEL :str
    LLM_BASE_URL :str
    EMBEDDING_API_KEY: str
    EMBEDDING_BASE_URL: str = "https://api.siliconflow.cn/v1"
    EMBEDDING_MODEL: str = "BAAI/bge-m3"

    # Chroma 向量库服务地址（docker 容器，宿主机映射 8001 -> 容器内 8000）
    # 注意不能用 8000：8000 是 FastAPI 后端自己的端口，两个服务会抢同一个端口
    CHROMA_HOST: str = "127.0.0.1"
    CHROMA_PORT: int = 8001

    model_config = SettingsConfigDict(
        env_file= BASE_DIR / ".env",
        env_file_encoding="UTF-8"
    )

settings = Settings()


UPLOAD_DIR = BASE_DIR / "uploads"
if not UPLOAD_DIR.exists():
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 100 *1024 *1024 #100M

ALLOWED_EXTENSIONS = { ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".zip",}

# 允许跨域访问的前端来源（开发环境 Vite 默认端口）
# 注意：前端已改为走 vite 的 /api 代理（同源），这里主要给直连 / 其他端口调试兜底
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
