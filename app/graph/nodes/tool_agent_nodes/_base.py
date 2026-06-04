from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from app.services.llm import get_llm
from app.config.settings import settings
from app.graph.state import AgentState


async def run_tool_agent(
    state: AgentState,
    tool_names: list[str],
    system_prompt: str,
) -> dict:
    """
    공통 Tool Agent 실행 헬퍼.
    - MCP Server(streamable-http)에서 전체 tool 로드 후 도메인 tool만 필터링
    - create_react_agent로 ReAct 루프 실행
    - 파라미터 부족 시 LLM이 자동으로 재질문 (tool 미호출)
    - 멀티스텝 필요 시 (사전 조회 → 예약) 자동으로 순차 처리
    """
    async with streamablehttp_client(settings.mcp_url) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            all_tools = await load_mcp_tools(session)

            tools = [t for t in all_tools if t.name in tool_names]
            agent = create_react_agent(get_llm(), tools, prompt=system_prompt)
            result = await agent.ainvoke({"messages": state["messages"]})

    return {"answer": result["messages"][-1].content}
