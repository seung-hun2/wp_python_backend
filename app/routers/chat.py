from fastapi import APIRouter
from app.services.chat_service import ChatService
from app.services.redis_service import RedisService
from app.services.kafka_service import KafkaService
from app.models.chat_model import ChatRequest, ChatResponse

router = APIRouter()
_service = ChatService(RedisService(), KafkaService())


@router.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    answer = await _service.chat(req.session_id, req.user_id, req.message)
    return ChatResponse(answer=answer)


@router.delete("/api/chat/{session_id}")
async def reset(session_id: str):
    await _service.clear_session(session_id)
    return {"message": "세션 초기화 완료"}
