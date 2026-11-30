import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException, RequestValidationError

from backend.app.common.response import Response
from backend.app.config import CORS_ORIGINS

logger = logging.getLogger(__name__)


class BusinessException(Exception):
    """自定义业务异常"""
    def __init__(self, message: str, code: int = 500):
        self.message = message
        self.code = code
        super().__init__(message)

async def business_exception_handler(request: Request, exc: BusinessException):
    return JSONResponse(status_code=200,
                        content=Response.error(code=exc.code, message=exc.message).model_dump()
                        )


async def http_exception_handler(request: Request, exc: HTTPException):
    """"http异常处理器"""
    return JSONResponse(status_code=exc.status_code,
                        content=Response.error(code=exc.status_code, message=exc.detail).model_dump()
                        )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """"参数异常处理器"""
    return JSONResponse(status_code=422,
                        content=Response.error(code=422, message="请求参数校验错误").model_dump()
                        )


async def global_exception_handler(request: Request, exc: Exception):
    """"全局异常处理器

    这个处理器由最外层 ServerErrorMiddleware 调用，位于 CORSMiddleware 之外，
    它返回的响应不会自动带 CORS 头，浏览器就会把 500 显示成跨域错误。
    因此这里手动补 CORS 头，并把真实堆栈打进日志，否则排查时看不到任何原因。
    """
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)

    response = JSONResponse(status_code=500,
                            content=Response.error(code=500, message="服务器内部错误").model_dump()
                            )

    origin = request.headers.get("origin")
    if origin in CORS_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Vary"] = "Origin"
    return response




