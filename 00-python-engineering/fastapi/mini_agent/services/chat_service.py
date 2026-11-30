import asyncio
from schemas.chat import ChatRequest, ChatResponse
from exceptions import BusinessException

class ChatService:

    def __init__(self):
        # 初始化用于保存历史对话的字典
        self.session = {}

    def add_message(self, session_id: str, role: str, content: str):
        # 如果会话不存在，初始化一个空列表
        if session_id not in self.session:
            self.session[session_id] = []

        # 将消息追加到对应会话的列表中
        self.session[session_id].append({
            "role":role,
            "content":content
        })

    def get_history(self, session_id: str):
        return self.session.get(session_id,[])

    async def chat(self, request: ChatRequest) -> ChatResponse:

        if not request.question.strip():
            raise BusinessException(10001, "问题不能为空")


        self.add_message(request.session_id,"user",request.question)
        await asyncio.sleep(2)
        answer = f"你刚才问的是：{request.question}"

        self.add_message(request.session_id,"assistant",answer)

        return ChatResponse(
        session_id=request.session_id,
        answer=answer,
        model=request.model
    )
    async def chat_stream(self, request: ChatRequest):
        self.add_message(request.session_id,"user",request.question)

        answer = f"你刚才问的是：{request.question}"

        for char in answer:
            await asyncio.sleep(0.1)  # 模拟逐字生成的延迟
            yield char

        self.add_message(request.session_id,"assistant",answer)


        

        