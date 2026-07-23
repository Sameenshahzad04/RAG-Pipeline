import os
import hashlib
from datetime import datetime
from fastapi import UploadFile
from config import config


def calculate_file_hash(file_path: str) -> str:
    """
    Calculate SHA256 hash for duplicate detection.
    
    """
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            sha256.update(block)
    return sha256.hexdigest()


def get_file_extension(filename: str) -> str:
    """Get file extension (pdf, docx, txt)."""
    return filename.split(".")[-1].lower() if "." in filename else ""


def generate_unique_filename(original_filename: str, upload_dir: str) -> str:
    """
    Add (1), (2) if filename exists.
    Example: report.pdf → report(1).pdf
    """
    name_parts = original_filename.rsplit(".", 1)
    name = name_parts[0]
    ext = name_parts[1] if len(name_parts) > 1 else ""
    
    counter = 1
    unique_name = original_filename
    
    while True:
        file_path = os.path.join(upload_dir, unique_name)
        if not os.path.exists(file_path):
            break
        unique_name = f"{name}({counter}).{ext}"
        counter += 1
    
    return unique_name


def save_uploaded_file(file: UploadFile, upload_dir: str,file_content) -> tuple:
    """Save file with unique name. Returns (file_path, filename)."""
    unique_filename = generate_unique_filename(file.filename, upload_dir)
    file_path = os.path.join(config.UPLOAD_DIR, unique_filename)
    
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    return file_path, unique_filename


def delete_file(file_path: str) -> bool:
    """Delete file from disk."""
    if os.path.exists(file_path):
        os.remove(file_path)
        return True
    return False