from langchain_openai import ChatOpenAI
from app.config.settings import settings


def get_llm(temperature: float = 0.0) -> ChatOpenAI:
    """
    내부 LLM 인스턴스 반환.
    내부 LLM이 OpenAI 호환 API(/v1/chat/completions)를 제공한다고 가정.
    호환이 아닌 경우 BaseChatModel 상속해서 커스텀 래퍼 작성 필요.
    """
    return ChatOpenAI(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model,
        temperature=temperature,
    )
