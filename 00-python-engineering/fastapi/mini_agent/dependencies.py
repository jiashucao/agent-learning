from services.chat_service import ChatService

chat_service = ChatService()


def get_chat_service() -> ChatService:
    return chat_service