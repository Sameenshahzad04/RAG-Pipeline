from pydantic import BaseModel
from typing import Literal, Optional, List
from datetime import datetime

# Status options (
DocumentStatus = Literal["uploaded", "processing", "ready", "failed"]



class DocumentBase(BaseModel):
    """Base schema with common fields."""
    filename: str
    original_filename: str
    file_type: str
    file_size: int

class DocumentCreate(DocumentBase):
    """Schema for creating a document."""
    file_path: str
    file_hash: str

class DocumentResponse(DocumentBase):
    """Schema for API response."""
    id: int
    file_hash: str
    status: DocumentStatus = "uploaded"
    extracted_text: Optional[str] = None
    total_pages: int = 0
    error_message: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    tables: Optional[List[dict]] = None
    class Config:
        from_attributes = True

# TABLE LOG SCHEMAS 

class TableLogResponse(BaseModel):
    """Schema for table log response."""
    id: int
    document_id: int
    page_number: int
    num_rows: Optional[int]
    num_columns: Optional[int]
    structured_data: Optional[str]
    
    class Config:
        from_attributes = True
class TableJSON(BaseModel):
    """Shape of each entry stored in Document.tables_json."""
    page_number: int
    table_index: int = 0
    num_rows: Optional[int] = None
    num_columns: Optional[int] = None
    structured_data: Optional[str] = None

# UPLOAD/DELETE RESPONSES 

class UploadResponse(BaseModel):
    """Schema for upload response."""
    message: str
    document: DocumentResponse
    tables_detected: int = 0

class DeleteResponse(BaseModel):
    """Schema for delete response."""
    message: str
    document_id: int
    tables_deleted: int