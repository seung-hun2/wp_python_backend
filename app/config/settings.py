from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redis_host: str = "localhost"
    redis_port: int = 6379
    kafka_bootstrap: str = "localhost:9092"

    # 내부 LLM - 전체 엔드포인트 URL (ChatOpenAI 방식의 base_url 아님)
    llm_base_url: str = "http://internal-llm/api/chat"
    llm_model: str = "gpt-oss-120b"
    llm_user_id: str = "service-account"   # User-Id 헤더 값
    llm_user_type: str = "service"          # User-Type 헤더 값
    llm_credential_key: str = ""            # 필요 시 헤더에 추가

    mcp_url: str = "http://localhost:8090/mcp"

    class Config:
        env_file = ".env"


settings = Settings()
