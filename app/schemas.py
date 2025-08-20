from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any, List

class FileUploadResponse(BaseModel):
    file_id: str
    filename: str
    status: str
    message: str

class FileProgress(BaseModel):
    file_id: str
    status: str
    progress: float

class FileMetadata(BaseModel):
    id: str
    filename: str
    status: str
    file_size: Optional[int]
    created_at: datetime
    
class FileContent(BaseModel):
    file_id: str
    filename: str
    status: str
    content: Optional[Any] = None
    message: Optional[str] = None

class FileList(BaseModel):
    files: List[FileMetadata]
    total: int

class Token(BaseModel):
    access_token: str
    token_type: str