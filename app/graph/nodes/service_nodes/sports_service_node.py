from langchain_core.prompts import ChatPromptTemplate
from app.services.llm import get_llm
from app.models.chat_model import ActionResult
from app.graph.state import AgentState

_SYSTEM = """당신은 체육시설 업무 담당 Service Agent입니다.
사용자 메시지를 분석해 어떤 행동인지 분류하세요.

[행동]
- query : 체육시설 가용 현황 조회 (헬스장/탁구장/배드민턴장/농구장)
- create: 체육시설 예약
- delete: 예약 취소"""

_prompt = ChatPromptTemplate.from_messages([
    ("system", _SYSTEM),
    ("placeholder", "{messages}"),
])

_chain = _prompt | get_llm(temperature=0.0).with_structured_output(ActionResult)


async def sports_service_node(state: AgentState) -> dict:
    result: ActionResult = await _chain.ainvoke({"messages": state["messages"]})
    return {"action": result.action.value}
