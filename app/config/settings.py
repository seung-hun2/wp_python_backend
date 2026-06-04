from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redis_host: str = "localhost"
    redis_port: int = 6379
    kafka_bootstrap: str = "localhost:9092"
    llm_base_url: str = "http://internal-llm/v1"
    llm_api_key: str = "internal-key"
    llm_model: str = "gpt-oss-120b"
    mcp_url: str = "http://localhost:8090/mcp"

    class Config:
        env_file = ".env"


settings = Settings()
