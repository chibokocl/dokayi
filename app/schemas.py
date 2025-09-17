from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class DissertationMetadataBase(BaseModel):
    title: str = Field(..., max_length=500)
    author_name: str = Field(..., max_length=200)
    department: str = Field(..., max_length=200)
    programme: str = Field(..., max_length=200)
    supervisor: str = Field(..., max_length=200)
    date: str = Field(..., max_length=100)
    degree_type: str = Field(default="BACHELOR DEGREE", max_length=50)
    abstract: Optional[str] = None
    acknowledgement: Optional[str] = None


class DissertationMetadataCreate(DissertationMetadataBase):
    pass


class DissertationMetadataUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=500)
    author_name: Optional[str] = Field(None, max_length=200)
    department: Optional[str] = Field(None, max_length=200)
    programme: Optional[str] = Field(None, max_length=200)
    supervisor: Optional[str] = Field(None, max_length=200)
    date: Optional[str] = Field(None, max_length=100)
    degree_type: Optional[str] = Field(None, max_length=50)
    abstract: Optional[str] = None
    acknowledgement: Optional[str] = None


class ChapterBase(BaseModel):
    title: str = Field(..., max_length=500)
    content: Optional[str] = None
    chapter_number: int


class ChapterCreate(ChapterBase):
    pass


class ChapterUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=500)
    content: Optional[str] = None
    chapter_number: Optional[int] = None


class Chapter(ChapterBase):
    id: int
    dissertation_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DissertationFileBase(BaseModel):
    filename: str = Field(..., max_length=255)
    file_type: str = Field(..., max_length=50)
    file_path: str = Field(..., max_length=500)
    file_size: Optional[int] = None


class DissertationFileCreate(DissertationFileBase):
    pass


class DissertationFile(DissertationFileBase):
    id: int
    dissertation_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversionJobBase(BaseModel):
    status: str = Field(default="pending", max_length=50)
    error_message: Optional[str] = None


class ConversionJobCreate(ConversionJobBase):
    dissertation_id: int


class ConversionJob(ConversionJobBase):
    id: int
    dissertation_id: int
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class Dissertation(DissertationMetadataBase):
    id: int
    status: str = Field(default="draft", max_length=50)
    created_at: datetime
    updated_at: Optional[datetime] = None
    chapters: List[Chapter] = []
    files: List[DissertationFile] = []
    
    class Config:
        from_attributes = True


class DissertationCreate(DissertationMetadataBase):
    pass


class DissertationUpdate(DissertationMetadataUpdate):
    status: Optional[str] = Field(None, max_length=50)


class ConversionRequest(BaseModel):
    dissertation_id: int
    include_abstract: bool = True
    include_acknowledgement: bool = True
    include_references: bool = True
    include_appendices: bool = True


class ConversionResponse(BaseModel):
    job_id: int
    status: str
    message: str
