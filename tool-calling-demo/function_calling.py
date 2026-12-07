import os
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

model = os.getenv("LLM_MODEL")

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL")
)

def add(a :int ,b:int)-> int:
    return a+b


def multiply(a:int,b:int)->int:
    return a * b

tool_registry = {
    "add":add,
    "multiply":multiply
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "计算两个整数的和",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "integer"},
                    "b": {"type": "integer"}
                },
                "required": ["a", "b"]
            }
        }
    }
]

if __name__ == "__main__":
    messages = [
        {"role": "user", "content": "调用工具计算123加456"}
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools
    )

    message = response.choices[0].message
    messages.append(message)

    for call in message.tool_calls or []:
        name = call.function.name
        arguments = json.loads(call.function.arguments)

        print("工具名称:", name)
        print("工具参数:", arguments)

        result = tool_registry[name](**arguments)

        print("执行结果:", result)

        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": str(result)
        })

    response = client.chat.completions.create(
        model=model,
        messages=messages
    )

    print(response.choices[0].message.content)