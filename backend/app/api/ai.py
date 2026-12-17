from fastapi import APIRouter, Depends, HTTPException, status
from google.genai.errors import APIError
from sqlalchemy.orm import Session

from app.api.deps import require_permission
from app.core.config import get_settings
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import AIAskRequest, AIAskResponse
from app.services.ai_service import ask_inventory_question

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


@router.post("/ask", response_model=AIAskResponse)
def ask_ai(
    payload: AIAskRequest,
    _: User = Depends(require_permission("inventory:read")),
    db: Session = Depends(get_db),
):
    try:
        answer = ask_inventory_question(db, payload.question)
        return AIAskResponse(answer=answer)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        )

    except APIError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The Gemini service is temporarily unavailable. Please try again.",
        )

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to process your inventory question.",
        )
