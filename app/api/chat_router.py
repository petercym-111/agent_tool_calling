from fastapi import APIRouter

from app.schemas.chat import ChatRequest
from app.services.llm_service import LLMService

router = APIRouter( prefix="/chat",tags=["Chat"])

service = LLMService()

@router.post("")
async def chat(request: ChatRequest):

    answer = await service.chat(request.message)

    return {"answer": answer }