from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import uuid
from app.models.database import get_db
from app.models.user import User
from app.models.document import Document
from app.models.schemas import ReportRequest, ReportResponse
from app.api.auth import get_current_user
from app.services.report_generator import report_generator

router = APIRouter()

@router.post("/{doc_id}")
async def generate_report(doc_id: uuid.UUID, request: ReportRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == doc_id, Document.user_id == current_user.id))
    document = result.scalars().first()
    
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
        
    doc_data = {
        "filename": document.filename,
        "status": document.status,
        "summary": document.summary,
        "entities": document.entities,
        "anomalies": document.anomalies
    }
    
    if request.format == "json":
        return Response(content=report_generator.generate_json_report(doc_data), media_type="application/json")
    elif request.format == "markdown":
        return Response(content=report_generator.generate_markdown_report(doc_data), media_type="text/markdown")
    elif request.format == "pdf":
        pdf_bytes = report_generator.generate_pdf_report(doc_data)
        return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=report_{document.filename}.pdf"})
    else:
        raise HTTPException(status_code=400, detail="Invalid report format requested")
