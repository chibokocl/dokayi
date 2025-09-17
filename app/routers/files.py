from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import DissertationFile
from app.services import FileService

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload/{dissertation_id}", response_model=DissertationFile, status_code=status.HTTP_201_CREATED)
def upload_file(
    dissertation_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload file for a dissertation"""
    # Validate file type
    allowed_extensions = ['.doc', '.docx', '.tex', '.pdf']
    file_extension = None
    if '.' in file.filename:
        file_extension = '.' + file.filename.split('.')[-1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Read file content
    file_content = file.file.read()
    
    # Save file
    service = FileService(db)
    try:
        saved_file = service.save_uploaded_file(file_content, file.filename, dissertation_id)
        return saved_file
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )


@router.get("/{file_id}", response_model=DissertationFile)
def get_file(
    file_id: int,
    db: Session = Depends(get_db)
):
    """Get file information by ID"""
    service = FileService(db)
    file = service.get_file(file_id)
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    return file


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_file(
    file_id: int,
    db: Session = Depends(get_db)
):
    """Delete file"""
    service = FileService(db)
    success = service.delete_file(file_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
