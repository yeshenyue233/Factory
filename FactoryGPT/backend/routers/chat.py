from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.agents.orchestrator import FactoryGPTOrchestrator
from backend.core.database import get_db
from backend.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/v1", tags=["chat"])
orchestrator = FactoryGPTOrchestrator()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    return await orchestrator.run(
        message=req.message,
        db=db,
        user_id=req.user_id,
        session_id=req.session_id,
        context=req.context,
    )
