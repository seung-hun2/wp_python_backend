from app.graph.nodes.tool_agent_nodes._base import run_tool_agent
from app.graph.state import AgentState

TOOLS = [
    "get_meeting_rooms",
    "reserve_meeting_room",
    "update_meeting_room",
    "cancel_meeting_room",
]

_ACTION_GUIDE = {
    "query":  "get_meeting_rooms tool로 가용 현황을 조회해 안내하세요.",
    "create": "get_meeting_rooms로 가용 여부를 먼저 확인한 후 reserve_meeting_room을 호출하세요.",
    "update": "update_meeting_room을 호출하세요. 예약번호가 없으면 사용자에게 물어보세요.",
    "delete": "cancel_meeting_room을 호출하세요. 예약번호가 없으면 사용자에게 물어보세요.",
}


def _build_prompt(user_id: str, action: str) -> str:
    return f"""당신은 회의실 담당 Tool Agent입니다.
사용자 사번(user_id): {user_id}
행동: {action} — {_ACTION_GUIDE.get(action, "")}

규칙:
- 필요한 파라미터(날짜, 시간대, 회의실 ID 등)가 없으면 tool을 호출하지 말고 사용자에게 먼저 물어보세요.
- user_id는 위에 제공된 값을 그대로 사용하세요.
- 날짜가 "내일", "오늘" 등이면 실제 날짜(yyyy-MM-dd)로 변환하세요.
- 회의실 ID를 모르면 get_meeting_rooms로 목록을 먼저 조회하세요."""


async def meeting_room_tool_agent_node(state: AgentState) -> dict:
    prompt = _build_prompt(state["user_id"], state["action"])
    return await run_tool_agent(state, TOOLS, prompt)
