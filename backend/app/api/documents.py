from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import uuid
import uuid
import asyncio
import logging
from app.models.database import get_db
from app.models.user import User
from app.models.document import Document, DocumentStatus
from app.models.schemas import DocumentUploadResponse, DocumentDetail, EntityResponse, AnomalyResponse
from app.api.auth import get_current_user
from app.services.storage_service import storage_service
from app.services.document_processor import document_processor
from app.services.rag_service import rag_service
from app.services.summarizer import summarizer_service
from app.services.entity_extractor import entity_extractor
from app.services.anomaly_detector import anomaly_detector
from app.services.moderation_service import moderation_service

logger = logging.getLogger(__name__)
router = APIRouter()

async def process_document_background(doc_id: uuid.UUID, user_id: uuid.UUID):
    loop = asyncio.get_event_loop()
    async for db in get_db():
        result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == user_id))
        document = result.scalars().first()
        if not document:
            return
            
        try:
            # 1. Process Document (OCR, Vision, etc.)
            processed_data = await document_processor.process_document(document.storage_path, document.file_type)
            document.extracted_text = processed_data.get("extracted_text", "")
            document.metadata_json = processed_data.get("metadata", {})
            
            # 2. Add to Vector Store (RAG) — run in thread to avoid blocking
            if document.extracted_text:
                await loop.run_in_executor(
                    None, rag_service.process_and_store, document.extracted_text, str(user_id), str(doc_id)
                )
            
            # Non-blocking delay to avoid rate limiting on free tier
            await asyncio.sleep(5)
            
            # Moderation Check before AI processing
            is_safe, reason = moderation_service.check_safety(document.extracted_text)
            
            if is_safe:
                # 3. Generate initial Summary — run in thread
                logger.info(f"Generating summary for doc {doc_id}...")
                document.summary = await loop.run_in_executor(
                    None, summarizer_service.summarize_text, document.extracted_text
                )
            
            # Non-blocking delay between AI calls
            await asyncio.sleep(5)
            
            if is_safe:
                # 4. Extract Entities — run in thread
                logger.info(f"Extracting entities for doc {doc_id}...")
                document.entities = await loop.run_in_executor(
                    None, entity_extractor.extract_entities, document.extracted_text
                )
            else:
                document.summary = f"Blocked by safety moderation: {reason}"
                document.entities = {"error": "Blocked by safety moderation"}
            
            document.status = DocumentStatus.ready.value
            await db.commit()
            
        except Exception as e:
            document.status = DocumentStatus.error.value
            document.metadata_json = {"error": str(e)}
            await db.commit()
        break # Only process once

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Read file
    file_bytes = await file.read()
    
    # Upload to storage
    storage_path = await storage_service.upload_file(file.filename, file_bytes, str(current_user.id))
    
    # Create DB entry
    new_doc = Document(
        user_id=current_user.id,
        filename=file.filename,
        file_type=file.content_type,
        file_size=len(file_bytes),
        storage_path=storage_path,
        status=DocumentStatus.processing.value
    )
    db.add(new_doc)
    await db.commit()
    await db.refresh(new_doc)
    
    # Run heavy processing in background
    background_tasks.add_task(process_document_background, new_doc.id, current_user.id)
    
    return {"id": new_doc.id, "filename": new_doc.filename, "status": new_doc.status, "message": "Document is processing in the background."}

@router.get("/", response_model=list[DocumentDetail])
async def list_documents(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.user_id == current_user.id))
    return result.scalars().all()

@router.get("/{doc_id}", response_model=DocumentDetail)
async def get_document(doc_id: uuid.UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == current_user.id))
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.delete("/{doc_id}")
async def delete_document(doc_id: uuid.UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == current_user.id))
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
        
    # Delete from storage
    await storage_service.delete_file(document.storage_path)
    
    # Delete from vector store
    from app.services.vector_store import vector_store_service
    vector_store_service.delete_document_vectors(str(doc_id))
    
    # Delete from DB
    await db.delete(document)
    await db.commit()
    
    return {"message": "Document deleted successfully"}

@router.post("/{doc_id}/summarize")
async def summarize_document(doc_id: uuid.UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == current_user.id))
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if not document.extracted_text:
        raise HTTPException(status_code=400, detail="Document has no extracted text to summarize")
        
    is_safe, reason = moderation_service.check_safety(document.extracted_text)
    if not is_safe:
        raise HTTPException(status_code=403, detail=f"Document blocked by safety moderation: {reason}")
        
    summary = summarizer_service.summarize_text(document.extracted_text)
    document.summary = summary
    await db.commit()
    return {"summary": summary}

@router.post("/{doc_id}/anomalies", response_model=AnomalyResponse)
async def detect_anomalies(doc_id: uuid.UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == current_user.id))
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if not document.extracted_text:
        raise HTTPException(status_code=400, detail="Document has no extracted text")
        
    anomalies = anomaly_detector.detect_anomalies(document.extracted_text)
    document.anomalies = anomalies
    await db.commit()
    return {"anomalies": anomalies}
