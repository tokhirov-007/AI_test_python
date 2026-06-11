from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ChatRequest, ChatResponse
from app.services.ai_service import chat_with_ai

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def ai_chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        answer = chat_with_ai(request.message, db)
        return ChatResponse(answer=answer)
    except Exception as e:
        err = str(e)
        if any(x in err.upper() for x in ("503", "429", "UNAVAILABLE")):
            raise HTTPException(
                status_code=503,
                detail="Gemini сейчас перегружен, попробуй через минуту",
            )
        raise HTTPException(status_code=500, detail=f"AI error: {err}")
