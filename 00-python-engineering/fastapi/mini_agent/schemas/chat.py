from pydantic import BaseModel


class ChatRequest(BaseModel):
    question: str
    session_id: str
    model: str = "deepseek-chat"
    temperature: float = 0.7


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    model: str