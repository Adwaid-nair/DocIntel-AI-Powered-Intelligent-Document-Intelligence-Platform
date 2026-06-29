from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.database import get_db
from app.models.user import User
from app.models.document import Document
from app.models.schemas import CompareRequest, CompareResponse
from app.api.auth import get_current_user
from app.services.comparator import comparator_service
from app.services.moderation_service import moderation_service

router = APIRouter()

@router.post("/", response_model=CompareResponse)
async def compare_documents(request: CompareRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    # Verify ownership of both docs
    result1 = await db.execute(select(Document).where(Document.id == request.document_id_1, Document.user_id == current_user.id))
    doc1 = result1.scalars().first()
    
    result2 = await db.execute(select(Document).where(Document.id == request.document_id_2, Document.user_id == current_user.id))
    doc2 = result2.scalars().first()
    
    if not doc1 or not doc2:
        raise HTTPException(status_code=404, detail="One or both documents not found")
        
    if not doc1.extracted_text or not doc2.extracted_text:
        raise HTTPException(status_code=400, detail="Both documents must have extracted text to compare")
        
    is_safe1, reason1 = moderation_service.check_safety(doc1.extracted_text)
    if not is_safe1:
        raise HTTPException(status_code=403, detail=f"Document 1 blocked by safety moderation: {reason1}")
        
    is_safe2, reason2 = moderation_service.check_safety(doc2.extracted_text)
    if not is_safe2:
        raise HTTPException(status_code=403, detail=f"Document 2 blocked by safety moderation: {reason2}")
        
    comparison_result = comparator_service.compare_documents(doc1.extracted_text, doc2.extracted_text)
    
    if "error" in comparison_result:
        raise HTTPException(status_code=500, detail=comparison_result["error"])
        
    return comparison_result
