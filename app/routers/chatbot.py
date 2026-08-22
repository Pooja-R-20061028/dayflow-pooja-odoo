from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.services.chatbot_service import answer

router = APIRouter(prefix="/ai/chat", tags=["AI - HR Chatbot"])


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    result = answer(db, req.employee_id, req.message)
    return result
