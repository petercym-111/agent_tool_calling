from fastapi import APIRouter
from fastapi import HTTPException

from app.schemas.chat import ChatRequest
from app.services.llm_service import LLMService

from app.services.tool_executor import (
    UnknownToolError,
    ToolTimeoutError,
    ToolExecutionError,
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