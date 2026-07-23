from database import Base, get_db
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

# Document table - stores file information
class Document(Base):
    __tablename__ = "documents"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # File information
    filename = Column(String, nullable=False, index=True) #Stored name
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, docx, txt
    file_size = Column(Integer, nullable=False)
    file_hash = Column(String, unique=True, index=True)  #Duplicate check
    
    # Status 
    status = Column(String, default="uploaded")  # uploaded, processing, ready, failed
    
    # Extraction results
    extracted_text = Column(Text, nullable=True)
    total_pages = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships (cascade delete - when doc deleted, these delete too)
    table_logs = relationship("TableLog", back_populates="document", cascade="all, delete-orphan")