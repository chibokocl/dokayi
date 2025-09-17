from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas import (
    Dissertation, DissertationCreate, DissertationUpdate, 
    Chapter, ChapterCreate, ChapterUpdate
)
from app.services import DissertationService

router = APIRouter(prefix="/dissertations", tags=["dissertations"])


@router.post("/", response_model=Dissertation, status_code=status.HTTP_201_CREATED)
def create_dissertation(
    dissertation: DissertationCreate,
    db: Session = Depends(get_db)
):
    """Create a new dissertation"""
    service = DissertationService(db)
    return service.create_dissertation(dissertation)


@router.get("/", response_model=List[Dissertation])
def get_dissertations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get list of dissertations"""
    service = DissertationService(db)
    return service.get_dissertations(skip=skip, limit=limit)


@router.get("/{dissertation_id}", response_model=Dissertation)
def get_dissertation(
    dissertation_id: int,
    db: Session = Depends(get_db)
):
    """Get dissertation by ID"""
    service = DissertationService(db)
    dissertation = service.get_dissertation(dissertation_id)
    if not dissertation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dissertation not found"
        )
    return dissertation


@router.put("/{dissertation_id}", response_model=Dissertation)
def update_dissertation(
    dissertation_id: int,
    dissertation_update: DissertationUpdate,
    db: Session = Depends(get_db)
):
    """Update dissertation"""
    service = DissertationService(db)
    dissertation = service.update_dissertation(
        dissertation_id, 
        dissertation_update.dict(exclude_unset=True)
    )
    if not dissertation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dissertation not found"
        )
    return dissertation


@router.delete("/{dissertation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dissertation(
    dissertation_id: int,
    db: Session = Depends(get_db)
):
    """Delete dissertation"""
    service = DissertationService(db)
    success = service.delete_dissertation(dissertation_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dissertation not found"
        )


@router.post("/{dissertation_id}/chapters", response_model=Chapter, status_code=status.HTTP_201_CREATED)
def add_chapter(
    dissertation_id: int,
    chapter: ChapterCreate,
    db: Session = Depends(get_db)
):
    """Add chapter to dissertation"""
    service = DissertationService(db)
    new_chapter = service.add_chapter(dissertation_id, chapter)
    if not new_chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dissertation not found"
        )
    return new_chapter


@router.get("/{dissertation_id}/chapters", response_model=List[Chapter])
def get_chapters(
    dissertation_id: int,
    db: Session = Depends(get_db)
):
    """Get chapters for a dissertation"""
    service = DissertationService(db)
    return service.get_chapters(dissertation_id)


@router.put("/chapters/{chapter_id}", response_model=Chapter)
def update_chapter(
    chapter_id: int,
    chapter_update: ChapterUpdate,
    db: Session = Depends(get_db)
):
    """Update chapter"""
    service = DissertationService(db)
    chapter = service.update_chapter(chapter_id, chapter_update.dict(exclude_unset=True))
    if not chapter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chapter not found"
        )
    return chapter


@router.delete("/chapters/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chapter(
    chapter_id: int,
    db: Session = Depends(get_db)
):
    """Delete chapter"""
    service = DissertationService(db)
    success = service.delete_chapter(chapter_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chapter not found"
        )
