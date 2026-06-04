import json
from aiokafka import AIOKafkaProducer
from app.config.settings import settings


class KafkaService:
    def __init__(self):
        self.producer: AIOKafkaProducer | None = None

    async def start(self):
        self.producer = AIOKafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap,
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
        )
        await self.producer.start()

    async def stop(self):
        if self.producer:
            await self.producer.stop()

    async def produce_history_log(
        self,
        session_id: str,
        user_id: str,
        user_msg: str,
        ai_msg: str,
        domain: str,
    ):
        await self.producer.send(
            "chat-history-log",
            key=session_id,
            value={
                "sessionId":   session_id,
                "userId":      user_id,
                "domain":      domain,
                "userMessage": user_msg,
                "aiMessage":   ai_msg,
            },
        )

    async def trigger_summary(self, session_id: str, user_id: str):
        await self.producer.send(
            "chat-summary-trigger",
            key=session_id,
            value={"sessionId": session_id, "userId": user_id},
        )
