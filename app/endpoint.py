# api/tool_router.py

from fastapi import APIRouter

from app.services.llm_service import LLMService
from app.services.tool_executor import ToolExecutor

router = APIRouter(prefix="/tool", tags=["Tool"])


@router.post("/chat")
async def chat(hello):

    messages = [
        {
            "role": "user",
            "content": "What is my horoscope? I am an Aquarius."
        }
    ]

    response = LLMService.first_call(messages)

    assistant_message = response.choices[0].message

    messages.append(assistant_message)

    for tool_call in assistant_message.tool_calls or []:

        tool_result = ToolExecutor.execute(tool_call)

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_result["tool_call_id"],
                "content": str(tool_result["content"]),
            }
        )

    final_response = LLMService.second_call(messages)

    return {
        "answer": final_response.choices[0].message.content
    }