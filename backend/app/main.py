import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from starlette.staticfiles import StaticFiles

from backend.app.config import UPLOAD_DIR, CORS_ORIGINS
from backend.app.models.user import User
from backend.app.models.lab import Lab
from backend.app.models.equipment import Equipment
from backend.app.models.reservation import Reservation


from backend.app.database import Base,engine
from backend.app.api import api
from backend.app.common.exceptions import BusinessException, business_exception_handler, http_exception_handler, validation_exception_handler, global_exception_handler, RequestValidationError
from starlette.middleware.cors import CORSMiddleware

from backend.app.services import reservation_service

Base.metadata.create_all(bind=engine)#自动创建数据库

#让未捕获异常的堆栈能打到控制台，否则 500 只有一句"服务器内部错误"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(reservation_service.run_expire_scan())
    yield
    task.cancel()

app = FastAPI(lifespan=lifespan)
origins = CORS_ORIGINS
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api)

#注册自定义异常
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

#挂载静态的文件访问目录
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

#全局兜底，必须放在最后注册
app.add_exception_handler(Exception, global_exception_handler)


@app.get('/')
def root():
    return {"message": "FastApi正在运行"}