from __future__ import annotations

import json
import redis.asyncio as aioredis
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from app.config.settings import settings


class RedisService:
    def __init__(self):
        self.client = aioredis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            decode_responses=True,
        )
        self.MAX_TURNS   = 20
        self.SHORT_TTL   = 7200    # 단기 이력 TTL: 2시간
        self.SUMMARY_TTL = 86400   # 요약 TTL: 24시간

    async def get_lc_messages(self, session_id: str, summary: str | None) -> list:
        """
        Redis 이력을 LangChain Message 객체 리스트로 반환.
        → state["messages"]에 직접 주입해서 사용.
        """
        raw = await self.client.lrange(f"chat:short:{session_id}", 0, -1)
        messages = []
        if summary:
            messages.append(SystemMessage(content=f"[이전 대화 요약] {summary}"))
        for item in raw:
            m = json.loads(item)
            if m["role"] == "user":
                messages.append(HumanMessage(content=m["content"]))
            else:
                messages.append(AIMessage(content=m["content"]))
        return messages

    async def get_summary(self, session_id: str) -> str | None:
        return await self.client.get(f"chat:summary:{session_id}")

    async def append_message(self, session_id: str, user_msg: str, ai_msg: str):
        key = f"chat:short:{session_id}"
        pipe = self.client.pipeline()
        pipe.rpush(key, json.dumps({"role": "user",      "content": user_msg}, ensure_ascii=False))
        pipe.rpush(key, json.dumps({"role": "assistant", "content": ai_msg},   ensure_ascii=False))
        pipe.expire(key, self.SHORT_TTL)
        await pipe.execute()

        # 최대 턴 초과 시 오래된 메시지 제거
        size = await self.client.llen(key)
        if size > self.MAX_TURNS * 2:
            await self.client.lpop(key)
            await self.client.lpop(key)

    async def get_turn_count(self, session_id: str) -> int:
        return (await self.client.llen(f"chat:short:{session_id}")) // 2

    async def save_summary(self, session_id: str, summary: str):
        await self.client.set(
            f"chat:summary:{session_id}", summary, ex=self.SUMMARY_TTL
        )

    async def clear_session(self, session_id: str):
        pipe = self.client.pipeline()
        pipe.delete(f"chat:short:{session_id}")
        pipe.delete(f"chat:summary:{session_id}")
        await pipe.execute()
