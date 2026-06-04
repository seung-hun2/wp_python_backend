from langchain_core.messages import HumanMessage
from app.services.redis_service import RedisService
from app.services.kafka_service import KafkaService
from app.graph.graph_builder import chat_graph

SUMMARY_TRIGGER_TURNS = 15


class ChatService:
    def __init__(self, redis: RedisService, kafka: KafkaService):
        self.redis = redis
        self.kafka = kafka

    async def chat(self, session_id: str, user_id: str, message: str) -> str:
        # 1. Redis 이력 + 요약 조회 → LangChain Message 리스트로 변환
        summary  = await self.redis.get_summary(session_id)
        history  = await self.redis.get_lc_messages(session_id, summary)
        messages = history + [HumanMessage(content=message)]

        # 2. LangGraph 실행
        #    흐름: orchestrator → {domain}_service → {domain}_tool
        result = await chat_graph.ainvoke({
            "messages":   messages,
            "session_id": session_id,
            "user_id":    user_id,
            "domain":     None,
            "action":     None,
            "answer":     None,
        })

        ai_answer = result.get("answer") or ""
        domain    = result.get("domain", "unknown")

        # 3. Redis 이력 업데이트
        await self.redis.append_message(session_id, message, ai_answer)

        # 4. Kafka 로그 produce
        await self.kafka.produce_history_log(
            session_id, user_id, message, ai_answer, domain
        )

        # 5. 요약 트리거 (15턴 도달 시)
        turn_count = await self.redis.get_turn_count(session_id)
        if turn_count >= SUMMARY_TRIGGER_TURNS:
            await self.kafka.trigger_summary(session_id, user_id)

        return ai_answer

    async def clear_session(self, session_id: str):
        await self.redis.clear_session(session_id)
