from sqlalchemy.orm import Session
from sqlalchemy import desc
from app import models
from typing import List, Optional
import json

def create_file_record(db: Session, file_id: str, filename: str, content_type: str, 
                      file_size: int, file_path: str):
    db_file = models.FileRecord(
        id=file_id,
        filename=filename,
        content_type=content_type,
        file_size=file_size,
        file_path=file_path,
        status="uploading",
        progress=0.0
    )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

def get_file_by_id(db: Session, file_id: str):
    return db.query(models.FileRecord).filter(models.FileRecord.id == file_id).first()

def get_files(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.FileRecord).order_by(desc(models.FileRecord.created_at)).offset(skip).limit(limit).all()

def get_files_count(db: Session):
    return db.query(models.FileRecord).count()

def update_file_progress(db: Session, file_id: str, progress: float, status: str = None):
    file_record = get_file_by_id(db, file_id)
    if file_record:
        file_record.progress = progress
        if status:
            file_record.status = status
        db.commit()

def update_file_content(db: Session, file_id: str, parsed_content: dict):
    file_record = get_file_by_id(db, file_id)
    if file_record:
        file_record.parsed_content = json.dumps(parsed_content)
        file_record.status = "ready"
        file_record.progress = 100.0
        db.commit()

def delete_file_record(db: Session, file_id: str):
    file_record = get_file_by_id(db, file_id)
    if file_record:
        db.delete(file_record)
        db.commit()
        return True
    return False