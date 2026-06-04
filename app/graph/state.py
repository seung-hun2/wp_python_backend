from __future__ import annotations

from typing import Annotated
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]  # 전체 대화 이력 (LangChain Message 객체)
    session_id: str
    user_id: str
    domain: str | None   # Orchestrator Agent 설정: meeting_room / parking / sports
    action: str | None   # Service Agent 설정: query / create / update / delete
    answer: str | None   # Tool Agent 설정: 최종 사용자 응답
