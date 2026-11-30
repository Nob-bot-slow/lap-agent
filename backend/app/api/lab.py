from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.common.response import Response
from backend.app.models.user import User
from backend.app.dependencies.auth import get_current_admin, get_current_user
from backend.app.database import get_db

from backend.app.models.lab import Lab
from backend.app.schemas.lab import LabResponse, LabCreateRequest, LabUpdateRequest
from backend.app.services import lab_service


router = APIRouter(prefix="/lab", tags=['实验室管理'])
@router.get("/list")
def get_lab_list(page: int = 1, page_size: int = 10, keywords: str | None = None,
                  current_user: User = Depends(get_current_user),
                  status: int | None = None,
                  db: Session = Depends(get_db)):
    res = lab_service.get_lab_page(db, page, page_size, keywords, status)
    return Response.success(data=res)

@router.get("/{lab_id}")
def get_lab_detail(lab_id: int,
                  current_user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    res = lab_service.get_lab_detail(db, lab_id)
    return Response.success(data=res)



@router.post("")
def create_lab(data: LabCreateRequest,
                current_admin: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """新增用户"""

    res = lab_service.create_lab(db, data)
    return Response.success(data=res)


@router.put("/{lab_id}")
def update_lab(lab_id: int,
                data: LabUpdateRequest,
                current_admin: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """更新用户信息"""
    res = lab_service.update_lab(db, lab_id, data)
    return Response.success(data=res)


@router.delete("/{lab_id}")
def delete_lab(lab_id: int,
                current_admin: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """删除用户"""
    lab_service.delete_lab(db, lab_id)
    return Response.success()
