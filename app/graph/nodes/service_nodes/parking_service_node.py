from langchain_core.prompts import ChatPromptTemplate
from app.services.llm import get_llm
from app.models.chat_model import ActionResult
from app.graph.state import AgentState

_SYSTEM = """당신은 주차 업무 담당 Service Agent입니다.
사용자 메시지를 분석해 어떤 행동인지 분류하세요.

[행동]
- query : 주차 가용 현황 조회
- create: 주차 등록
- delete: 주차 등록 취소"""

_prompt = ChatPromptTemplate.from_messages([
    ("system", _SYSTEM),
    ("placeholder", "{messages}"),
])

_chain = _prompt | get_llm(temperature=0.0).with_structured_output(ActionResult)


async def parking_service_node(state: AgentState) -> dict:
    result: ActionResult = await _chain.ainvoke({"messages": state["messages"]})
    return {"action": result.action.value}
