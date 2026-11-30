from operator import or_
from sqlalchemy.orm import Session

from backend.app.common.exceptions import BusinessException
from backend.app.common.response import PageResponse
from backend.app.schemas.lab import LabResponse, LabCreateRequest, LabUpdateRequest
from backend.app.models.lab import Lab


def get_lab_page(
        db: Session,
        page: int,
        page_size: int,
        keywords: str | None=None,
        status: int | None=None
):
    """分页模糊查询"""
    query = db.query(Lab)
    if keywords:
        query = query.filter(Lab.name.ilike(f"%{keywords}%"))
    if status is not None:
        query = query.filter(Lab.status == status)
    total = query.count()
    items = (query.order_by(Lab.id.desc()).offset((page - 1) * page_size).limit(page_size).all())
    return PageResponse(list=[LabResponse.model_validate(item) for item in items], total=total)

def create_lab(db: Session, data: LabCreateRequest):
    """新增用户"""
    exist = db.query(Lab).filter(Lab.name == data.name).first()
    if exist:
        raise BusinessException(message="实验室已存在")

    lab = Lab(
        name=data.name,
        location=data.location,
        capacity=data.capacity,
        open_time=data.open_time,
        close_time=data.close_time,
        description=data.description,
        img=data.img,
        status=data.status
    )
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)


def update_lab(db: Session, lab_id: int,data: LabUpdateRequest):
    """更新用户信息"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(message="实验室不存在")

    payload = data.model_dump(exclude_none=True)
    for filed, value in payload.items():
        setattr(lab, filed, value)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)


def delete_lab(db: Session, lab_id : int):
    """删除实验室"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(message="实验室不存在")
    db.delete(lab)
    db.commit()


def get_lab_detail(
        db: Session,
        lab_id: int
):
    """获取实验室详情"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(message="实验室不存在")
    return LabResponse.model_validate(lab)
