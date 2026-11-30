from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.common.response import Response
from backend.app.models.user import User
from backend.app.dependencies.auth import  get_current_user,get_current_admin
from backend.app.database import get_db

from backend.app.models.lab import Lab
from backend.app.schemas.equipment import EquipmentResponse, EquipmentCreateRequest, EquipmentUpdateRequest
from backend.app.services import equipment_service


router = APIRouter(prefix="/equipment", tags=['设备管理'])
@router.get("/list")
def get_equipment_list(page: int = 1, page_size: int = 10, keywords: str | None = None,
                 lab_id: int | None = None,
                  current_user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    res = equipment_service.get_equipment_page(db, page, page_size, keywords, lab_id)
    return Response.success(data=res)



@router.post("")
def create_equipment(data: EquipmentCreateRequest,
                current_admin: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """新增用户"""

    res = equipment_service.create_equipment(db, data)
    return Response.success(data=res)


@router.put("/{equipment_id}")
def update_equipment(equipment_id: int,
                data: EquipmentUpdateRequest,
                current_admin: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """更新用户信息"""
    res = equipment_service.update_equipment(db, equipment_id, data)
    return Response.success(data=res)


@router.delete("/{equipment_id}")
def delete_equipment(equipment_id: int,
                current_admin: User = Depends(get_current_admin),
                db: Session = Depends(get_db)):
    """删除用户"""
    equipment_service.delete_equipment(db, equipment_id)
    return Response.success()
