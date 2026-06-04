from langchain_core.prompts import ChatPromptTemplate
from app.services.llm import get_llm
from app.models.chat_model import DomainResult
from app.graph.state import AgentState

_SYSTEM = """당신은 회사 포털 AI 어시스턴트의 Orchestrator Agent입니다.
사용자 메시지를 분석해 어떤 업무 도메인인지 분류하세요.

[도메인]
- meeting_room : 회의실 관련 (예약, 조회, 수정, 취소)
- parking      : 주차 관련 (등록, 조회, 취소)
- sports       : 체육시설 관련 (헬스장/탁구장/배드민턴장/농구장 예약, 조회, 취소)"""

_prompt = ChatPromptTemplate.from_messages([
    ("system", _SYSTEM),
    ("placeholder", "{messages}"),
])

_chain = _prompt | get_llm(temperature=0.0).with_structured_output(DomainResult)


async def orchestrator_node(state: AgentState) -> dict:
    result: DomainResult = await _chain.ainvoke({"messages": state["messages"]})
    return {"domain": result.domain.value}


def route_to_service(state: AgentState) -> str:
    """conditional_edge 라우팅: domain 값 → {domain}_service 노드로 이동"""
    return f"{state['domain']}_service"
