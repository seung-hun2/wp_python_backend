from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routers import chat
from app.services.kafka_service import KafkaService

kafka_service = KafkaService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await kafka_service.start()
    yield
    await kafka_service.stop()


app = FastAPI(title="DS Portal Chat API", lifespan=lifespan)
app.include_router(chat.router)
