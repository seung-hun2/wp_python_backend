from langgraph.graph import StateGraph, START, END
from app.graph.state import AgentState
from app.graph.nodes.orchestrator_node import orchestrator_node, route_to_service
from app.graph.nodes.service_nodes.meeting_room_service_node import meeting_room_service_node
from app.graph.nodes.service_nodes.parking_service_node      import parking_service_node
from app.graph.nodes.service_nodes.sports_service_node       import sports_service_node
from app.graph.nodes.tool_agent_nodes.meeting_room_tool_agent_node import meeting_room_tool_agent_node
from app.graph.nodes.tool_agent_nodes.parking_tool_agent_node      import parking_tool_agent_node
from app.graph.nodes.tool_agent_nodes.sports_tool_agent_node       import sports_tool_agent_node


def build_graph():
    builder = StateGraph(AgentState)

    # 노드 등록
    builder.add_node("orchestrator",          orchestrator_node)
    builder.add_node("meeting_room_service",  meeting_room_service_node)
    builder.add_node("parking_service",       parking_service_node)
    builder.add_node("sports_service",        sports_service_node)
    builder.add_node("meeting_room_tool",     meeting_room_tool_agent_node)
    builder.add_node("parking_tool",          parking_tool_agent_node)
    builder.add_node("sports_tool",           sports_tool_agent_node)

    # START → orchestrator
    builder.add_edge(START, "orchestrator")

    # orchestrator → service node (conditional: domain 기준)
    builder.add_conditional_edges("orchestrator", route_to_service, {
        "meeting_room_service": "meeting_room_service",
        "parking_service":      "parking_service",
        "sports_service":       "sports_service",
    })

    # service node → tool agent node (direct: 도메인별 1:1 대응)
    builder.add_edge("meeting_room_service", "meeting_room_tool")
    builder.add_edge("parking_service",      "parking_tool")
    builder.add_edge("sports_service",       "sports_tool")

    # tool agent node → END
    builder.add_edge("meeting_room_tool", END)
    builder.add_edge("parking_tool",      END)
    builder.add_edge("sports_tool",       END)

    return builder.compile()


# 앱 시작 시 1회 컴파일
chat_graph = build_graph()
