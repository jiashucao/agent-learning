from fastapi import FastAPI
from fasr.responses import StreamingResponse
import asyncio

app = FastAPI()

async def generate():
    for i in range(5):
        yield f"消息 {i}\n"
        await asyncio.sleep(1)


@app.get("/stream")
async def stream():
    return StreamingResponse(generate(), media_type="text/plain")

    