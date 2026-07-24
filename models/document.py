

from database import Base, get_db
from sqlalchemy import JSON, Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    
    # File information
    filename = Column(String, nullable=False, index=True)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_hash = Column(String, unique=True, index=True)
    
    # Status
    status = Column(String, default="uploaded")
    
    # Extraction results
    # metadata = Column(JSON)
    extracted_text = Column(Text, nullable=True)
    total_pages = Column(Integer, default=0)
    
    # ← ADD THIS: Store tables as JSON (no separate table needed)
    tables_json = Column(JSON, nullable=True, default=list)
    
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Keep relationship for now (can remove later if you drop TableLog)
    table_logs = relationship("TableLog", back_populates="document", cascade="all, delete-orphan")
    