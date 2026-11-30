from operator import or_
from sqlalchemy.orm import Session

from backend.app.common.exceptions import BusinessException
from backend.app.common.response import PageResponse
from backend.app.models.lab import Lab
from backend.app.schemas.equipment import EquipmentResponse, EquipmentCreateRequest, EquipmentUpdateRequest
from backend.app.models.equipment import Equipment


def get_equipment_page(
        db: Session,
        page: int,
        page_size: int,
        keywords: str | None = None,
        lab_id: int | None = None

):
    """分页模糊查询设备"""
    query = db.query(Equipment)
    if lab_id:
        query = query.filter(Equipment.lab_id == lab_id)

    if keywords:
        query = query.filter(Equipment.name.ilike(f"%{keywords}%"))
    total = query.count()
    items = (query.order_by(Equipment.id.desc()).offset((page - 1) * page_size).limit(page_size).all())
    result = []
    for item in items:
        data = EquipmentResponse.model_validate(item)
        data.lab_name = item.lab.name if item.lab else None
        result.append(data)

    return PageResponse(list=result, total=total)


def create_equipment(db: Session, data: EquipmentCreateRequest):
    """新增设备"""
    exist = db.query(Equipment).filter(Equipment.name == data.name).first()
    if exist:
        raise BusinessException(message="设备已存在")

    equipment = Equipment(
        **data.model_dump()
    )
    db.add(equipment)
    db.commit()
    db.refresh(equipment)
    res = EquipmentResponse.model_validate(equipment)
    res.lab_name = equipment.lab.name if equipment.lab else None
    return res


def update_equipment(db: Session, equipment_id: int, data: EquipmentUpdateRequest):
    """更新设备信息"""
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise BusinessException(message="设备不存在")

    payload = data.model_dump(exclude_none=True)
    lab_id = payload.get("lab_id", equipment.lab_id)
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(message="实验室不存在")

    exist = db.query(Equipment).filter(Equipment.name == payload.get("name", equipment.name),
                                       Equipment.lab_id == lab_id,
                                       Equipment.id != equipment.id).first()
    if exist:
        raise BusinessException(message="设备不能同名")

    for filed, value in payload.items():
        setattr(equipment, filed, value)
    db.commit()
    db.refresh(equipment)
    res = EquipmentResponse.model_validate(equipment)
    res.lab_name = equipment.lab.name if equipment.lab else None
    return res


def delete_equipment(db: Session, equipment_id: int):
    """删除设备"""
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise BusinessException(message="设备不存在")
    db.delete(equipment)
    db.commit()
