import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.database import Base
import enum

class DocumentStatus(str, enum.Enum):
    processing = "processing"
    ready = "ready"
    error = "error"

class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    filename = Column(String, nullable=False)
    file_type = Column(String)
    file_size = Column(Integer)
    storage_path = Column(String, nullable=False)
    
    upload_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default=DocumentStatus.processing.value)
    
    extracted_text = Column(String)
    summary = Column(String)
    
    entities = Column(JSONB)
    metadata_json = Column(JSONB)
    anomalies = Column(JSONB)

    owner = relationship("User", back_populates="documents")
