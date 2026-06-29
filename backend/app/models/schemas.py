from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid

# --- Auth Schemas ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class GoogleLoginRequest(BaseModel):
    token: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserOut(BaseModel):
    id: uuid.UUID
    email: EmailStr
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# --- Document Schemas ---
class DocumentUploadResponse(BaseModel):
    id: uuid.UUID
    filename: str
    status: str
    message: str

class DocumentDetail(BaseModel):
    id: uuid.UUID
    filename: str
    file_type: Optional[str]
    file_size: Optional[int]
    upload_date: datetime
    status: str
    extracted_text: Optional[str]
    summary: Optional[str]
    entities: Optional[Dict[str, Any]]
    metadata_json: Optional[Dict[str, Any]]
    anomalies: Optional[Dict[str, Any]]

    class Config:
        from_attributes = True

# --- Query Schemas ---
class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]

# --- Compare Schemas ---
class CompareRequest(BaseModel):
    document_id_1: uuid.UUID
    document_id_2: uuid.UUID

class CompareResponse(BaseModel):
    similarity_score: float
    differences: Dict[str, Any]
    summary: str

# --- Report Schemas ---
class ReportRequest(BaseModel):
    format: str = "json"  # "json", "markdown", "pdf"

class ReportResponse(BaseModel):
    report_url: Optional[str]
    content: Optional[str]

# --- Feature Schemas ---
class EntityResponse(BaseModel):
    entities: Dict[str, Any]

class AnomalyResponse(BaseModel):
    anomalies: Dict[str, Any]
