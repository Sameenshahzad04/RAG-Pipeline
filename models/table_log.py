from database import Base
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

# Table logs - stores information about tables found in documents
class TableLog(Base):
    __tablename__ = "table_logs"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key to documents table
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False, index=True)
    
    # Table location
    page_number = Column(Integer, nullable=False)
    table_index = Column(Integer, default=0)
    
    # Table structure
    num_rows = Column(Integer, nullable=True)
    num_columns = Column(Integer, nullable=True)
    
    # Extracted content
    # extracted_text = Column(Text, nullable=True)
    structured_data = Column(Text, nullable=True)
    # markdown_table = Column(Text, nullable=True)
    
    # Quality
    # extraction_quality = Column(String, nullable=True)  # good, partial, poor
    # quality_notes = Column(Text, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship back to document
    document = relationship("Document", back_populates="table_logs")