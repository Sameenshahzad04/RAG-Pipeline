from sqlalchemy.orm import Session
from fastapi import HTTPException, BackgroundTasks
from models.document import Document
from models.table_log import TableLog
from schemas.document_schema import DocumentResponse, TableLogResponse
from services.extractor import document_extractor
from utils.file_handler import calculate_file_hash, save_uploaded_file, delete_file, get_file_extension
from config import config
from database import SessionLocal
import os
from datetime import datetime



def check_duplicate(file_hash: str, db: Session) -> bool:
    """Check if file with same content exists."""
    existing = db.query(Document).filter(Document.file_hash == file_hash).first()
    return existing is not None



def process_document(doc_id: int):
    """Process document in background with its own session."""

    db = SessionLocal()
    try:
        doc = db.query(Document).filter(Document.id == doc_id).first()
        if not doc:
            db.close()
            return
        
        # CHECK IF FILE EXISTS BEFORE PROCESSING
        if not os.path.exists(doc.file_path):
            raise FileNotFoundError(f"❌File not found: {doc.file_path}")


        # Check file is not empty
        if os.path.getsize(doc.file_path) == 0:
            raise ValueError("❌Cannot process empty file")
        
        doc.status = "processing"
        db.commit()
        
        # Extract based on file type
        if doc.file_type == "pdf":
            result = document_extractor.extract_from_pdf(doc.file_path)
        elif doc.file_type == "docx":
            result = document_extractor.extract_from_docx(doc.file_path)
        elif doc.file_type == "txt":
            result = document_extractor.extract_from_txt(doc.file_path)
        else:
            raise ValueError(f"Unsupported type: {doc.file_type}")
        
        # Update document
        doc.extracted_text = result["text"]
        doc.total_pages = result["total_pages"]
        doc.status = "ready"
        doc.processed_at = datetime.now()

        #store tables as json in document tabel

        doc.tables_json=result["tables"]

        # Log tables
        for table_data in result["tables"]:
            table_log = TableLog(
                document_id=doc.id,
                page_number=table_data["page_number"],
                table_index=table_data["table_index"],
                num_rows=table_data["num_rows"],
                num_columns=table_data["num_columns"],
                structured_data=table_data["structured_data"]
            )
            db.add(table_log)
        
        db.commit()
        print(f"✅ Document {doc_id} processed - Tables: {len(result['tables'])}")
        
    except Exception as e:
        doc.status = "failed"
        doc.error_message = str(e)
        db.commit()
        print(f"❌ Document {doc_id} failed: {str(e)}---error in doc handler")
    finally:
        db.close()
def upload_document(file, db: Session, background_tasks: BackgroundTasks):
    """
    Handle document upload.
    Check duplicate content, save file, create DB record.
    """
    ext = get_file_extension(file.filename)
    
    # Validate extension
    if ext not in config.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Type '{ext}' not allowed")


    #  READ FILE CONTENT ONCE
    file_content = file.file.read()

    # Check if file is empty
    if len(file_content) == 0:
        raise HTTPException(status_code=400, detail="Cannot upload empty file")
    
    #  Save temporarily for hash check
    temp_path = os.path.join(config.UPLOAD_DIR, f"temp_{file.filename}")
    with open(temp_path, "wb") as f:
        f.write(file_content)  # Use saved content
    
    # Calculate hash
    file_hash = calculate_file_hash(temp_path)
    # Check duplicate content
    if check_duplicate(file_hash, db):
        os.remove(temp_path)
        raise HTTPException(status_code=409, detail="File with same content already exists")
    
    # Save with unique name
    file_path,unique_filename = save_uploaded_file(file, config.UPLOAD_DIR,file_content)

    # DELETE TEMP FILE
    os.remove(temp_path) 
    file_size = os.path.getsize(file_path)
    
    # Create document record
    doc = Document(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_type=ext,
        file_size=file_size,
        file_hash=file_hash,
        status="uploaded",
          tables_json=[] 
    )
    
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    # Background processing
    background_tasks.add_task(process_document, doc.id)
    
    return DocumentResponse.model_validate(doc)


def get_all_documents(db: Session):
    """Get all documents."""
    return db.query(Document).order_by(Document.created_at.desc()).all()


def get_document_tables(doc_id: int, db: Session):
    """Get tables from JSON column (no separate query needed)."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return []
    return doc.tables_json or []

def delete_document(doc_id: int, db: Session):
    """Delete document and all related data."""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    
    if doc.status == "processing":
        raise HTTPException(status_code=400, detail="Cannot delete while processing")
    
    tables_count = db.query(TableLog).filter(TableLog.document_id == doc_id).count()
    
    # Delete file
    delete_file(doc.file_path)
    
    # Delete document (cascade deletes table_logs)
    db.delete(doc)
    db.commit()
    
    return {
        "message": "Deleted successfully",
        "document_id": doc_id,
        "tables_deleted": tables_count
    }