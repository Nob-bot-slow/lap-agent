import os
import shutil
import time
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File

from backend.app.common.exceptions import BusinessException
from backend.app.common.response import Response
from backend.app.config import MAX_FILE_SIZE, UPLOAD_DIR
from backend.app.schemas.file import FileResponse

router =  APIRouter(prefix="/files", tags=["文件管理"])

@router.post("/upload")
def upload(file: UploadFile = File(...)):
    """文件上传到接口"""
    if not file.filename:
        raise BusinessException(message="文件名不能为空")
    #原始文件名
    original_name = os.path.basename(file.filename)
    #文件后缀
    ext = Path(original_name).suffix.lower()
    from backend.app.config import ALLOWED_EXTENSIONS
    if ext not in ALLOWED_EXTENSIONS:
        raise BusinessException(message=f"不支持的文件后缀：{ext}")

    #文件大小的校验
    if file.size and file.size > MAX_FILE_SIZE:
        raise  BusinessException(message=f"文件不能超过{MAX_FILE_SIZE // 1024 // 1024}Mb")

    #设置唯一文件名称
    disk_name = f"{int(time.time() * 1000)}_{uuid4().hex[:8]}{ext}"
    save_path = UPLOAD_DIR / disk_name

    #流式写文件
    with open(save_path,"wb") as f:
        shutil.copyfileobj(file.file,f)

    return Response.success(
        data=FileResponse(
            original_name=original_name,
            disk_name=disk_name,
            size=file.size,
            url=f"/uploads/{disk_name}",
        )
    )