from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Dissertation(Base):
    __tablename__ = "dissertations"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    author_name = Column(String(200), nullable=False)
    department = Column(String(200), nullable=False)
    programme = Column(String(200), nullable=False)
    supervisor = Column(String(200), nullable=False)
    date = Column(String(100), nullable=False)
    degree_type = Column(String(50), default="BACHELOR DEGREE")
    abstract = Column(Text)
    acknowledgement = Column(Text)
    status = Column(String(50), default="draft")  # draft, processing, completed, error
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    chapters = relationship("Chapter", back_populates="dissertation", cascade="all, delete-orphan")
    files = relationship("DissertationFile", back_populates="dissertation", cascade="all, delete-orphan")


class Chapter(Base):
    __tablename__ = "chapters"
    
    id = Column(Integer, primary_key=True, index=True)
    dissertation_id = Column(Integer, ForeignKey("dissertations.id"), nullable=False)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    chapter_number = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    dissertation = relationship("Dissertation", back_populates="chapters")


class DissertationFile(Base):
    __tablename__ = "dissertation_files"
    
    id = Column(Integer, primary_key=True, index=True)
    dissertation_id = Column(Integer, ForeignKey("dissertations.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)  # word, latex, pdf
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    dissertation = relationship("Dissertation", back_populates="files")


class ConversionJob(Base):
    __tablename__ = "conversion_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    dissertation_id = Column(Integer, ForeignKey("dissertations.id"), nullable=False)
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    dissertation = relationship("Dissertation")
