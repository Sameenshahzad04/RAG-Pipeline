from pypdf import PdfReader
from docx import Document as DocxDocument 
from utils.file_handler import calculate_file_hash
from services.table_detector import extract_tables_from_pdf, extract_tables_from_docx


class DocumentExtractor:
    """Extract text and tables from documents."""
    
    def extract_from_pdf(self, file_path):
        """Extract text from PDF."""
        text_parts = []
        
        reader = PdfReader(file_path)
        total_pages = len(reader.pages)
        
        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text_parts.append(f"--- PAGE {page_num} ---\n{text}")
        
        tables = extract_tables_from_pdf(file_path)
        
        return {
            "text": "\n".join(text_parts),
            "total_pages": total_pages,
            "tables": tables
        }
    
    def extract_from_docx(self, file_path):
        """Extract text from DOCX."""
        text_parts = []
        
        doc = DocxDocument(file_path)
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)
        
        tables = extract_tables_from_docx(file_path)
        
        return {
            "text": "\n".join(text_parts),
            "total_pages": 1,
            "tables": tables
        }
    
    def extract_from_txt(self, file_path):
        """Extract text from TXT."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except:
            with open(file_path, 'r', encoding='latin-1') as f:
                text = f.read()
        
        return {
            "text": text,
            "total_pages": 1,
            "tables": []
        }


document_extractor = DocumentExtractor()