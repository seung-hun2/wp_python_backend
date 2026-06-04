from pydantic import BaseModel
from enum import Enum


class DomainKey(str, Enum):
    MEETING_ROOM = "meeting_room"
    PARKING      = "parking"
    SPORTS       = "sports"


class ActionType(str, Enum):
    QUERY  = "query"   # 조회
    CREATE = "create"  # 예약/등록
    UPDATE = "update"  # 수정
    DELETE = "delete"  # 취소


class DomainResult(BaseModel):
    domain: DomainKey
    reason: str


class ActionResult(BaseModel):
    action: ActionType
    reason: str


class ChatRequest(BaseModel):
    session_id: str
    user_id: str
    message: str


class ChatResponse(BaseModel):
    answer: str
