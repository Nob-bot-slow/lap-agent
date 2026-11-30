import asyncio

from sqlalchemy.orm import Session
from sqlalchemy.testing import in_
from datetime import datetime
from backend.app.common.exceptions import BusinessException
from backend.app.common.response import PageResponse
from backend.app.database import SessionLocal
from backend.app.models.equipment import Equipment
from backend.app.models.lab import Lab
from backend.app.models.user import User
from backend.app.schemas.reservation import ReservationCreateRequest, ReservationResponse
from backend.app.models.reservation import Reservation


def get_reservation_page_list(db: Session, current_user: User, page: int, page_size: int, status: int | None = None):
    """查询预约的记录"""
    query = db.query(Reservation)
    if current_user.role != "admin":
        query = query.filter(Reservation.user_id == current_user.id)

    if status is not None:
        query = query.filter(Reservation.status == status)
    total = query.count()
    items = query.order_by(Reservation.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for item in items:
        res = ReservationResponse.model_validate(item)
        res.user_name = item.user.name if item.user else None
        res.lab_name = item.lab.name if item.lab else None
        res.equipment_name = item.equipment.name if item.equipment else None
        res.type = "设备" if item.equipment_id else "实验室"
        result.append(res)

    return PageResponse(list=result, total=total)


def create_reservation(db: Session, current_user: User, data: ReservationCreateRequest):
    """创建预约"""
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M")
    if data.date < current_date:
        raise BusinessException("预约日期不能早于当前日期")
    if data.end_time < data.start_time:
        raise BusinessException("结束时间不能早于开始时间")
    if data.date == current_date and data.start_time < current_time:
        raise BusinessException("预约时间不能早于当前时间")

    lab = db.query(Lab).filter(Lab.id == data.lab_id).first()
    if not lab:
        raise BusinessException("实验室不存在")
    if lab.status != 1:
        raise BusinessException("实验室不可用")

    if lab.open_time > data.start_time or lab.close_time < data.end_time:
        raise BusinessException("实验室时间冲突")

    # equipment_id不为空，则表示这次预约的是实验室设备
    if data.equipment_id:
        equipment = db.query(Equipment).filter(Equipment.id == data.equipment_id).first()

        if not equipment:
            raise BusinessException("设备不存在")
        if equipment.status != 1:
            raise BusinessException("设备不可用")

    # 实验室或者设备是否可预约状态

    query = db.query(Reservation).filter(
        Reservation.lab_id == data.lab_id,
        Reservation.date == data.date,
        Reservation.status.in_([0, 1]),  # 0表示审核，1已通过
        Reservation.start_time < data.end_time,
        Reservation.end_time > data.start_time
    )

    if data.equipment_id:
        query = query.filter(Reservation.equipment_id == data.equipment_id)  # 表示预约设备
    else:
        query = query.filter(Reservation.equipment_id.is_(None))  # 表示预约实验室
    if query.first():
        raise BusinessException(message="该时段已预约")

    reservation_model = Reservation(
        user_id=current_user.id,
        lab_id=data.lab_id,
        equipment_id=data.equipment_id,
        start_time=data.start_time,
        end_time=data.end_time,
        date=data.date,
        remark=data.remark,
        status=0  # 0表示待审核
    )
    db.add(reservation_model)
    db.commit()


def cancel_reservation(db: Session, current_user: User, reservation_id: int):
    item = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not item:
        raise BusinessException("预约不存在")
    if item.user_id != current_user.id:
        raise BusinessException("无权限取消他人预约", code=403)
    if item.status != 0:
        raise BusinessException("预约已审核，无法取消")
    item.status = 3
    db.commit()


def audit_reservation(db: Session, reservation_id: int, status: int):
    """管理员审核预约"""
    if status not in [1, 2]:
        raise BusinessException(message="审核状态错误")
    item = db.query(Reservation).filter(Reservation.id == reservation_id).first()
    if not item:
        raise BusinessException(message="预约记录不存在")
    if item.status != 0:
        raise BusinessException(message="当前状态不支持审核")
    item.status = status
    db.commit()


def expire_pending_reservations():
    """批量取消过期的预约单"""
    db = SessionLocal()
    try:
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M")
        items = db.query(Reservation).filter(
            Reservation.status == 0
        ).all()
        changed = False
        for item in items:
            if item.date < today or (item.date == today and item.end_time <= time):
                item.status = 3
                changed = True
        if changed:
            db.commit()
    finally:
        db.close()



async def run_expire_scan():
    """1分钟一次"""
    while True:
        print("异步任务正在执行中")
        expire_pending_reservations()
        await asyncio.sleep(60)