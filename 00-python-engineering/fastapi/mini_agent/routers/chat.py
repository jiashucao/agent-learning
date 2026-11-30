from fastapi import APIRouter,Depends
from schemas.chat import ChatRequest, ChatResponse
from services.chat_service import ChatService
from fastapi.responses import StreamingResponse
from dependencies import get_chat_service

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest,
chat_service:ChatService = Depends(get_chat_service)):
    return await chat_service.chat(request)


@router.post("/stream")
async def chat_stream(request: ChatRequest,
chat_service:ChatService = Depends(get_chat_service)):
    return StreamingResponse(
        chat_service.chat_stream(request),
        media_type="text/plain"
    )

@router.get("/history")
async def get_history(session_id : str,
chat_service:ChatService = Depends(get_chat_service)):
    return {
        "session_id" : session_id,
        "history":chat_service.get_history(session_id)
    }