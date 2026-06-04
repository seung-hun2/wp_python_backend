import json
from typing import Any, List, Sequence, Type, Union

import httpx
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.messages.tool import ToolCall
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.prompt_values import ChatPromptValue
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import BaseTool
from langchain_core.utils.function_calling import convert_to_openai_tool
from pydantic import BaseModel, Field

from app.config.settings import settings


class CustomInternalLLM(BaseChatModel):
    """
    내부 LLM API 커스텀 래퍼.
    - 인증: Authorization 헤더 대신 User-Id / User-Type 헤더 사용
    - 요청/응답 포맷: OpenAI 호환 (choices[0].message.content / tool_calls)
    """

    model_name: str = Field(default="")
    temperature: float = Field(default=0.0)
    tools_payload: List[dict] = Field(default_factory=list)  # bind_tools 에서 설정

    @property
    def _llm_type(self) -> str:
        return "internal-llm"

    # ── 메시지 변환 ──────────────────────────────────────────────────────────

    def _to_api_messages(self, messages: List[BaseMessage]) -> List[dict]:
        """LangChain 메시지 → 내부 LLM API 형식"""
        result = []
        for msg in messages:
            if isinstance(msg, SystemMessage):
                result.append({"role": "system", "content": str(msg.content)})

            elif isinstance(msg, HumanMessage):
                result.append({"role": "user", "content": str(msg.content)})

            elif isinstance(msg, AIMessage):
                api_msg: dict = {"role": "assistant", "content": msg.content or ""}
                if msg.tool_calls:
                    api_msg["tool_calls"] = [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {
                                "name": tc["name"],
                                "arguments": json.dumps(tc["args"]),
                            },
                        }
                        for tc in msg.tool_calls
                    ]
                result.append(api_msg)

            elif isinstance(msg, ToolMessage):
                result.append(
                    {
                        "role": "tool",
                        "tool_call_id": msg.tool_call_id,
                        "content": str(msg.content),
                    }
                )
            else:
                result.append({"role": "user", "content": str(msg.content)})
        return result

    # ── 요청 공통 ────────────────────────────────────────────────────────────

    def _build_payload(self, messages: List[BaseMessage]) -> dict:
        payload: dict = {
            "model": self.model_name or settings.llm_model,
            "messages": self._to_api_messages(messages),
            "temperature": self.temperature,
            "stream": False,
        }
        if self.tools_payload:
            payload["tools"] = self.tools_payload
            payload["tool_choice"] = "auto"
        return payload

    def _build_headers(self) -> dict:
        return {
            "User-Id": settings.llm_user_id,
            "User-Type": settings.llm_user_type,
            "Accept": "text/event-stream; charset=utf-8",
        }

    # ── 응답 파싱 ────────────────────────────────────────────────────────────

    def _parse_response(self, resp_json: dict) -> AIMessage:
        msg = resp_json["choices"][0]["message"]
        content = msg.get("content") or ""
        tool_calls_raw = msg.get("tool_calls") or []

        if tool_calls_raw:
            tool_calls = [
                ToolCall(
                    id=tc["id"],
                    name=tc["function"]["name"],
                    args=json.loads(tc["function"]["arguments"]),
                )
                for tc in tool_calls_raw
            ]
            return AIMessage(content=content, tool_calls=tool_calls)

        return AIMessage(content=content)

    # ── 동기 / 비동기 호출 ───────────────────────────────────────────────────

    def _generate(self, messages: List[BaseMessage], stop=None, **kwargs) -> ChatResult:
        import requests

        resp = requests.post(
            settings.llm_base_url,
            headers=self._build_headers(),
            data=json.dumps(self._build_payload(messages)),
            timeout=None,
        )
        resp.raise_for_status()
        return ChatResult(
            generations=[ChatGeneration(message=self._parse_response(resp.json()))]
        )

    async def _agenerate(
        self, messages: List[BaseMessage], stop=None, **kwargs
    ) -> ChatResult:
        async with httpx.AsyncClient(timeout=None) as client:
            resp = await client.post(
                settings.llm_base_url,
                headers=self._build_headers(),
                content=json.dumps(self._build_payload(messages)),
            )
            resp.raise_for_status()
        return ChatResult(
            generations=[ChatGeneration(message=self._parse_response(resp.json()))]
        )

    # ── Tool Agent 지원 ──────────────────────────────────────────────────────

    def bind_tools(
        self,
        tools: Sequence[Union[BaseTool, dict]],
        **kwargs: Any,
    ) -> "CustomInternalLLM":
        """create_react_agent 가 내부적으로 호출. OpenAI function 형식으로 변환."""
        tools_payload = [
            tool if isinstance(tool, dict) else convert_to_openai_tool(tool)
            for tool in tools
        ]
        return self.model_copy(update={"tools_payload": tools_payload})

    # ── Orchestrator / Service Agent 지원 ────────────────────────────────────

    def with_structured_output(
        self, schema: Type[BaseModel], **kwargs: Any
    ) -> RunnableLambda:
        """
        JSON 프롬프트 방식으로 구조화 출력.
        LLM 응답에서 Pydantic 모델로 자동 파싱.
        """
        parser = PydanticOutputParser(pydantic_object=schema)
        instructions = parser.get_format_instructions()

        def _inject_format_instructions(input_: Any) -> List[BaseMessage]:
            # ChatPromptValue → list[BaseMessage] 변환
            if isinstance(input_, ChatPromptValue):
                msgs = list(input_.to_messages())
            elif isinstance(input_, list):
                msgs = list(input_)
            else:
                msgs = [input_]

            # 시스템 메시지에 JSON 출력 지시 추가
            for i, msg in enumerate(msgs):
                if isinstance(msg, SystemMessage):
                    msgs[i] = SystemMessage(
                        content=msg.content + f"\n\n{instructions}"
                    )
                    return msgs

            # 시스템 메시지 없으면 맨 앞에 삽입
            msgs.insert(0, SystemMessage(content=instructions))
            return msgs

        return RunnableLambda(_inject_format_instructions) | self | parser


# ── 팩토리 함수 ──────────────────────────────────────────────────────────────

def get_llm(temperature: float = 0.0) -> CustomInternalLLM:
    return CustomInternalLLM(
        model_name=settings.llm_model,
        temperature=temperature,
    )
