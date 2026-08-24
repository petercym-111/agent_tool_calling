from fastapi import APIRouter

from app.schemas.chat import ChatRequest
from app.services.llm_service import LLMService
from fastapi import HTTPException

from app.services.tool_executor import (
    UnknownToolError,
    ToolTimeoutError,
    ToolExecutionError,
)

from app.services.llm_service import (
    EmptyModelResponseError,
    AgentLoopLimitError
)

router = APIRouter( prefix="/chat",tags=["Chat"])

service = LLMService()

@router.post("")
async def chat(request: ChatRequest):
    try:

        answer = await service.chat(request.message)

        return {
            "answer": answer
        }

    except UnknownToolError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except ToolTimeoutError as e:

        raise HTTPException(
            status_code=504,
            detail=str(e)
        )

    except ToolExecutionError as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    except EmptyModelResponseError:

        return {
            "answer": "",
            "error": {
                "code": "EMPTY_MODEL_RESPONSE",
                "message": (
                    "The AI model did not return a valid response."
                ),
            },
        }

    except AgentLoopLimitError:

        return {
            "answer": "",
            "error": {
                "code": "AGENT_LOOP_LIMIT",
                "message": (
                    "The AI agent could not complete the "
                    "request within the allowed execution limit."
                ),
            },
        }
