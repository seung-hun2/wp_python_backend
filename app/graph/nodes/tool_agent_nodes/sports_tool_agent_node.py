from app.graph.nodes.tool_agent_nodes._base import run_tool_agent
from app.graph.state import AgentState

TOOLS = [
    "get_sports_facilities",
    "reserve_sports_facility",
    "cancel_sports_reservation",
]

_ACTION_GUIDE = {
    "query":  "get_sports_facilities tool로 체육시설 가용 현황을 조회해 안내하세요.",
    "create": "get_sports_facilities로 시설 목록과 가용 시간을 먼저 확인한 후 reserve_sports_facility를 호출하세요.",
    "delete": "cancel_sports_reservation을 호출하세요. 예약번호가 없으면 사용자에게 물어보세요.",
}


def _build_prompt(user_id: str, action: str) -> str:
    return f"""당신은 체육시설 담당 Tool Agent입니다.
사용자 사번(user_id): {user_id}
행동: {action} — {_ACTION_GUIDE.get(action, "")}

규칙:
- 필요한 파라미터(날짜, 시설 ID, 시간대 등)가 없으면 tool을 호출하지 말고 사용자에게 먼저 물어보세요.
- user_id는 위에 제공된 값을 그대로 사용하세요.
- 날짜가 "내일", "오늘" 등이면 실제 날짜(yyyy-MM-dd)로 변환하세요.
- 시설 종류(헬스장/탁구장/배드민턴장/농구장)가 불분명하면 get_sports_facilities로 목록을 먼저 조회하세요."""


async def sports_tool_agent_node(state: AgentState) -> dict:
    prompt = _build_prompt(state["user_id"], state["action"])
    return await run_tool_agent(state, TOOLS, prompt)
