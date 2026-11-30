from fastapi import FastAPI
from routers.chat import router as chat_router
from routers.document import router as document_router
from fastapi import Request
from fastapi.responses import JSONResponse
from exceptions import BusinessException
app = FastAPI(
    title="Mini Agent API",
    version="1.0.0",
    description="A simple Agent backend service"
)


app.include_router(chat_router, prefix="/api/v1")
app.include_router(document_router, prefix="/api/v1")

@app.get("/health")
async def health():
    return {
        "status": "ok"
    }

@app.exception_handler(BusinessException)
async def bussiness_exception_handler(request:Request,exc:BusinessException):
    return JSONResponse(
        status_code=400,
        content={
            "code": exc.code,
            "message": exc.message
        }
    )

