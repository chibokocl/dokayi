import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models import Dissertation, Chapter, DissertationFile, ConversionJob
from app.schemas import DissertationCreate, ChapterCreate, ConversionRequest
from app.latex_generator import IRDPLaTeXGenerator, WordDocumentParser, DissertationMetadata


class DissertationService:
    """Service class for dissertation operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path("uploads")
        self.output_dir = Path("output")
        self.upload_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
    
    def create_dissertation(self, dissertation_data: DissertationCreate) -> Dissertation:
        """Create a new dissertation"""
        db_dissertation = Dissertation(**dissertation_data.dict())
        self.db.add(db_dissertation)
        self.db.commit()
        self.db.refresh(db_dissertation)
        return db_dissertation
    
    def get_dissertation(self, dissertation_id: int) -> Optional[Dissertation]:
        """Get dissertation by ID"""
        return self.db.query(Dissertation).filter(Dissertation.id == dissertation_id).first()
    
    def get_dissertations(self, skip: int = 0, limit: int = 100) -> List[Dissertation]:
        """Get list of dissertations"""
        return self.db.query(Dissertation).offset(skip).limit(limit).all()
    
    def update_dissertation(self, dissertation_id: int, dissertation_data: dict) -> Optional[Dissertation]:
        """Update dissertation"""
        db_dissertation = self.get_dissertation(dissertation_id)
        if not db_dissertation:
            return None
        
        for field, value in dissertation_data.items():
            if value is not None:
                setattr(db_dissertation, field, value)
        
        self.db.commit()
        self.db.refresh(db_dissertation)
        return db_dissertation
    
    def delete_dissertation(self, dissertation_id: int) -> bool:
        """Delete dissertation and associated files"""
        db_dissertation = self.get_dissertation(dissertation_id)
        if not db_dissertation:
            return False
        
        # Delete associated files from filesystem
        for file in db_dissertation.files:
            file_path = Path(file.file_path)
            if file_path.exists():
                file_path.unlink()
        
        self.db.delete(db_dissertation)
        self.db.commit()
        return True
    
    def add_chapter(self, dissertation_id: int, chapter_data: ChapterCreate) -> Optional[Chapter]:
        """Add chapter to dissertation"""
        db_dissertation = self.get_dissertation(dissertation_id)
        if not db_dissertation:
            return None
        
        db_chapter = Chapter(
            dissertation_id=dissertation_id,
            **chapter_data.dict()
        )
        self.db.add(db_chapter)
        self.db.commit()
        self.db.refresh(db_chapter)
        return db_chapter
    
    def get_chapters(self, dissertation_id: int) -> List[Chapter]:
        """Get chapters for a dissertation"""
        return self.db.query(Chapter).filter(Chapter.dissertation_id == dissertation_id).order_by(Chapter.chapter_number).all()
    
    def update_chapter(self, chapter_id: int, chapter_data: dict) -> Optional[Chapter]:
        """Update chapter"""
        db_chapter = self.db.query(Chapter).filter(Chapter.id == chapter_id).first()
        if not db_chapter:
            return None
        
        for field, value in chapter_data.items():
            if value is not None:
                setattr(db_chapter, field, value)
        
        self.db.commit()
        self.db.refresh(db_chapter)
        return db_chapter
    
    def delete_chapter(self, chapter_id: int) -> bool:
        """Delete chapter"""
        db_chapter = self.db.query(Chapter).filter(Chapter.id == chapter_id).first()
        if not db_chapter:
            return False
        
        self.db.delete(db_chapter)
        self.db.commit()
        return True


class FileService:
    """Service class for file operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path("uploads")
        self.output_dir = Path("output")
        self.upload_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
    
    def save_uploaded_file(self, file_content: bytes, filename: str, dissertation_id: int) -> DissertationFile:
        """Save uploaded file and create database record"""
        # Create dissertation-specific directory
        dissertation_dir = self.upload_dir / str(dissertation_id)
        dissertation_dir.mkdir(exist_ok=True)
        
        # Save file
        file_path = dissertation_dir / filename
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Determine file type
        file_type = self._get_file_type(filename)
        
        # Create database record
        db_file = DissertationFile(
            dissertation_id=dissertation_id,
            filename=filename,
            file_type=file_type,
            file_path=str(file_path),
            file_size=len(file_content)
        )
        self.db.add(db_file)
        self.db.commit()
        self.db.refresh(db_file)
        
        return db_file
    
    def _get_file_type(self, filename: str) -> str:
        """Determine file type from extension"""
        ext = Path(filename).suffix.lower()
        if ext in ['.doc', '.docx']:
            return 'word'
        elif ext == '.tex':
            return 'latex'
        elif ext == '.pdf':
            return 'pdf'
        else:
            return 'other'
    
    def get_file(self, file_id: int) -> Optional[DissertationFile]:
        """Get file by ID"""
        return self.db.query(DissertationFile).filter(DissertationFile.id == file_id).first()
    
    def delete_file(self, file_id: int) -> bool:
        """Delete file and database record"""
        db_file = self.get_file(file_id)
        if not db_file:
            return False
        
        # Delete file from filesystem
        file_path = Path(db_file.file_path)
        if file_path.exists():
            file_path.unlink()
        
        # Delete database record
        self.db.delete(db_file)
        self.db.commit()
        return True


class ConversionService:
    """Service class for document conversion operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)
    
    def start_conversion(self, conversion_request: ConversionRequest) -> ConversionJob:
        """Start document conversion process"""
        # Create conversion job record
        db_job = ConversionJob(
            dissertation_id=conversion_request.dissertation_id,
            status="pending"
        )
        self.db.add(db_job)
        self.db.commit()
        self.db.refresh(db_job)
        
        # Start conversion process (in background)
        self._process_conversion(db_job.id, conversion_request)
        
        return db_job
    
    def _process_conversion(self, job_id: int, conversion_request: ConversionRequest):
        """Process document conversion"""
        try:
            # Update job status
            db_job = self.db.query(ConversionJob).filter(ConversionJob.id == job_id).first()
            db_job.status = "processing"
            self.db.commit()
            
            # Get dissertation
            dissertation = self.db.query(Dissertation).filter(Dissertation.id == conversion_request.dissertation_id).first()
            if not dissertation:
                raise Exception("Dissertation not found")
            
            # Get chapters
            chapters = self.db.query(Chapter).filter(Chapter.dissertation_id == conversion_request.dissertation_id).order_by(Chapter.chapter_number).all()
            
            # Convert chapters to dict format
            chapters_data = []
            for chapter in chapters:
                chapters_data.append({
                    'title': chapter.title,
                    'content': chapter.content or ''
                })
            
            # Create LaTeX generator
            generator = IRDPLaTeXGenerator()
            
            # Set metadata
            generator.metadata = DissertationMetadata(
                title=dissertation.title,
                author_name=dissertation.author_name,
                department=dissertation.department,
                programme=dissertation.programme,
                supervisor=dissertation.supervisor,
                date=dissertation.date,
                degree_type=dissertation.degree_type,
                abstract=dissertation.abstract or '',
                acknowledgement=dissertation.acknowledgement or ''
            )
            
            # Generate LaTeX content
            latex_content = generator.generate_complete_document(
                chapters_data,
                include_abstract=conversion_request.include_abstract,
                include_acknowledgement=conversion_request.include_acknowledgement,
                include_references=conversion_request.include_references,
                include_appendices=conversion_request.include_appendices
            )
            
            # Create output directory for this dissertation
            dissertation_output_dir = self.output_dir / str(dissertation.id)
            dissertation_output_dir.mkdir(exist_ok=True)
            
            # Save LaTeX file
            latex_file_path = dissertation_output_dir / "dissertation.tex"
            with open(latex_file_path, 'w', encoding='utf-8') as f:
                f.write(latex_content)
            
            # Create references.bib file
            bib_file_path = dissertation_output_dir / "references.bib"
            bib_content = self._generate_bib_template()
            with open(bib_file_path, 'w', encoding='utf-8') as f:
                f.write(bib_content)
            
            # Create compilation scripts
            self._create_compilation_scripts(dissertation_output_dir)
            
            # Save LaTeX file record
            from app.services import FileService
            file_service = FileService(self.db)
            file_service.save_uploaded_file(
                latex_content.encode('utf-8'),
                "dissertation.tex",
                dissertation.id
            )
            
            # Update job status
            db_job.status = "completed"
            self.db.commit()
            
        except Exception as e:
            # Update job status with error
            db_job = self.db.query(ConversionJob).filter(ConversionJob.id == job_id).first()
            db_job.status = "failed"
            db_job.error_message = str(e)
            self.db.commit()
    
    def _generate_bib_template(self) -> str:
        """Generate bibliography template"""
        return """% References file for IRDP dissertation
% Add your references here following the IRDP citation style

@article{example2023,
    author = {Author, A.},
    title = {Example Article Title},
    journal = {Journal Name},
    volume = {1},
    number = {1},
    pages = {1--10},
    year = {2023}
}

@book{example2022,
    author = {Author, B.},
    title = {Example Book Title},
    publisher = {Publisher Name},
    address = {City},
    year = {2022}
}
"""
    
    def _create_compilation_scripts(self, output_dir: Path):
        """Create compilation scripts"""
        # Linux/Mac script
        compile_script = """#!/bin/bash
# Compilation script for IRDP dissertation

echo "Compiling LaTeX document..."
pdflatex dissertation.tex
bibtex dissertation
pdflatex dissertation.tex
pdflatex dissertation.tex

echo "Compilation complete!"
echo "Output: dissertation.pdf"
"""
        
        script_path = output_dir / "compile.sh"
        with open(script_path, 'w') as f:
            f.write(compile_script)
        script_path.chmod(0o755)
        
        # Windows batch file
        batch_script = """@echo off
echo Compiling LaTeX document...
pdflatex dissertation.tex
bibtex dissertation
pdflatex dissertation.tex
pdflatex dissertation.tex

echo Compilation complete!
echo Output: dissertation.pdf
pause
"""
        
        with open(output_dir / "compile.bat", 'w') as f:
            f.write(batch_script)
    
    def get_conversion_job(self, job_id: int) -> Optional[ConversionJob]:
        """Get conversion job by ID"""
        return self.db.query(ConversionJob).filter(ConversionJob.id == job_id).first()
    
    def get_conversion_jobs(self, dissertation_id: int) -> List[ConversionJob]:
        """Get conversion jobs for a dissertation"""
        return self.db.query(ConversionJob).filter(ConversionJob.dissertation_id == dissertation_id).order_by(ConversionJob.created_at.desc()).all()
