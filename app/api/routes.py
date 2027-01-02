from fastapi import APIRouter, HTTPException
from app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from app.services.conversation import ConversationService

router = APIRouter(prefix="/api/v1", tags=["recommendations"])
service = ConversationService()

@router.post("/recommend", response_model=RecommendationResponse)
def recommend(request: RecommendationRequest):
    try:
        return service.recommend(request.session_id, request.query, request.top_k)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Recommendation service failed.") from exc

@router.post("/sessions/{session_id}/reset")
def reset_session(session_id: str):
    service.reset(session_id)
    return {"status": "reset", "session_id": session_id}

@router.get("/health")
def health():
    try:
        count = service.retriever.count()
        return {"status": "ok", "index_status": "ready", "catalogue_count": count}
    except Exception as exc:
        return {"status": "degraded", "index_status": str(exc), "catalogue_count": 0}
