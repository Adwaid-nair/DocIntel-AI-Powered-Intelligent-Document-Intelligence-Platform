from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import uuid
from app.models.database import get_db
from app.models.user import User
from app.models.document import Document
from app.models.schemas import QueryRequest, QueryResponse
from app.api.auth import get_current_user
from app.services.rag_service import rag_service
from app.services.moderation_service import moderation_service

router = APIRouter()

@router.post("/", response_model=QueryResponse)
async def query_all_documents(request: QueryRequest, current_user: User = Depends(get_current_user)):
    """Ask a question against all documents owned by the user."""
    is_safe, reason = moderation_service.check_safety(request.query)
    if not is_safe:
        raise HTTPException(status_code=403, detail=f"Query blocked by safety moderation: {reason}")
        
    response = rag_service.query(request.query, user_id=str(current_user.id))
    return response

@router.post("/{doc_id}", response_model=QueryResponse)
async def query_specific_document(doc_id: uuid.UUID, request: QueryRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Ask a question against a specific document."""
    is_safe, reason = moderation_service.check_safety(request.query)
    if not is_safe:
        raise HTTPException(status_code=403, detail=f"Query blocked by safety moderation: {reason}")
        
    # Verify ownership
    result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == current_user.id))
    if not result.scalars().first():
        raise HTTPException(status_code=404, detail="Document not found")
        
    response = rag_service.query(request.query, user_id=str(current_user.id), document_id=str(doc_id))
    return response
