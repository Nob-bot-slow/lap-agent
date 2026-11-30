from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse
from backend.app.common.response import Response
from backend.app.dependencies.auth import get_current_user
from backend.app.database import get_db, SessionLocal
from backend.app.models.user import User
from backend.app.schemas.ai import ChatRequest, ChatMessage
from backend.app.services import ai_service, agent_service
import json

router = APIRouter(prefix="/ai", tags=["AI相关的API"])
def _sse_line(payload: dict) -> str:
    """拼一条 SSE 帧，以空行结束。"""
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
@router.post("/chat/stream")
async def chat_stream(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    # 只保存标量 ID，不把鉴权依赖中的 ORM 对象交给流式工具。
    user_id = current_user.id
    async def event_gen():
        # 生成器开始执行时才创建会话，流结束或取消时关闭。
        with SessionLocal() as db:
            stream_user = db.get(User, user_id)
            # 鉴权完成后账号仍可能被删除或禁用，执行工具前再次核对。
            if stream_user is None or stream_user.status != 1:
                yield _sse_line({"type": "error", "message": "用户不存在或已被禁用，请重新登录"})
                return
            async for event in agent_service.stream_agent(db, stream_user, data):
                yield _sse_line(event)
    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )