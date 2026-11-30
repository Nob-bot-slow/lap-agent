from fastapi import APIRouter
from backend.app.api.auth import router as auth_router
from backend.app.api.userdetail import router as user_router
from backend.app.api.files import router as files_router
from backend.app.api.lab import router as lab_router
from backend.app.api.reservation import router as reservation_router
from backend.app.api.equipment import router as equipment_router
from backend.app.api.ai import router as ai_router



api = APIRouter(prefix="/api")

api.include_router(auth_router)
api.include_router(user_router)
api.include_router(files_router)
api.include_router(lab_router)
api.include_router(equipment_router)
api.include_router(ai_router)
api.include_router(reservation_router)