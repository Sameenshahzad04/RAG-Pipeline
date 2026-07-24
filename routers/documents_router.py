from fastapi import APIRouter, Depends, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from schemas.document_schema import DocumentResponse, UploadResponse, DeleteResponse, TableLogResponse,TableJSON
from handlers.document_handler import upload_document, get_all_documents, get_document_tables, delete_document
from typing import List

document_routes = APIRouter(prefix="/api/documents", tags=["documents"])


@document_routes.post("/upload", response_model=UploadResponse)
def upload_doc(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = None
):
    """Upload a new document."""
    doc = upload_document(file, db, background_tasks)
    
    return UploadResponse(
        message="Uploaded successfully",
        document=doc,
        tables_detected=len(doc.tables) if doc.tables else 0
    )


@document_routes.get("/", response_model=List[DocumentResponse])
def show_documents(db: Session = Depends(get_db)):
    """List all documents - now includes tables_json!"""
    return get_all_documents(db)


@document_routes.get("/{doc_id}/tables", response_model=List[TableJSON])
def show_tables(doc_id: int, db: Session = Depends(get_db)):
    """Get table logs for document."""
    return get_document_tables(doc_id, db)

@document_routes.delete("/{doc_id}", response_model=DeleteResponse)
def delete_doc(doc_id: int, db: Session = Depends(get_db)):
    """Delete document."""
    return delete_document(doc_id, db)
