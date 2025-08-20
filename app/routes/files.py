from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
import asyncio
import json

from app.database import get_db
from app import crud, schemas
# Make sure file_service.py exists in the app directory.
from app.services.file_service import save_file, remove_file
from app.services.parser import parse_file
from app.utils.auth import verify_token, create_access_token

router = APIRouter()

async def process_file_task(file_id: str, file_path: str):
    from app.database import SessionLocal
    db = SessionLocal()
    
    try:
        crud.update_file_progress(db, file_id, 10.0, "processing")
        
        for p in [25.0, 50.0, 75.0]:
            await asyncio.sleep(1)
            crud.update_file_progress(db, file_id, p)
        
        result = await parse_file(file_path, file_id)
        crud.update_file_content(db, file_id, result)
        
    except Exception as e:
        crud.update_file_progress(db, file_id, 0.0, "failed")
    finally:
        db.close()

@router.post("/files", response_model=schemas.FileUploadResponse)
async def upload_file(
    bg_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: str = Depends(verify_token)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file")
    
    file_id, file_path = await save_file(file)
    
    crud.create_file_record(
        db=db,
        file_id=file_id,
        filename=file.filename,
        content_type=file.content_type,
        file_size=getattr(file, 'size', 0),
        file_path=file_path
    )
    
    bg_tasks.add_task(process_file_task, file_id, file_path)
    
    return schemas.FileUploadResponse(
        file_id=file_id,
        filename=file.filename,
        status="uploading",
        message="Upload started"
    )

@router.get("/files/{file_id}/progress", response_model=schemas.FileProgress)
async def get_progress(
    file_id: str,
    db: Session = Depends(get_db),
    user: str = Depends(verify_token)
):
    record = crud.get_file_by_id(db, file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    
    return schemas.FileProgress(
        file_id=file_id,
        status=record.status,
        progress=record.progress
    )

@router.get("/files/{file_id}", response_model=schemas.FileContent)
async def get_file_content(
    file_id: str,
    db: Session = Depends(get_db),
    user: str = Depends(verify_token)
):
    record = crud.get_file_by_id(db, file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    
    if record.status in ["uploading", "processing"]:
        return schemas.FileContent(
            file_id=file_id,
            filename=record.filename,
            status=record.status,
            message="Still processing"
        )
    
    if record.status == "failed":
        return schemas.FileContent(
            file_id=file_id,
            filename=record.filename,
            status=record.status,
            message="Processing failed"
        )
    
    content = None
    if record.parsed_content:
        content = json.loads(record.parsed_content)
    
    return schemas.FileContent(
        file_id=file_id,
        filename=record.filename,
        status=record.status,
        content=content
    )

@router.get("/files", response_model=schemas.FileList)
async def list_files(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    user: str = Depends(verify_token)
):
    files = crud.get_files(db, skip=skip, limit=limit)
    total = crud.get_files_count(db)
    
    file_list = [
        schemas.FileMetadata(
            id=f.id,
            filename=f.filename,
            status=f.status,
            file_size=f.file_size,
            created_at=f.created_at
        )
        for f in files
    ]
    
    return schemas.FileList(files=file_list, total=total)

@router.delete("/files/{file_id}")
async def delete_file(
    file_id: str,
    db: Session = Depends(get_db),
    user: str = Depends(verify_token)
):
    record = crud.get_file_by_id(db, file_id)
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    
    remove_file(record.file_path)
    crud.delete_file_record(db, file_id)
    
    return {"message": "Deleted"}

@router.post("/auth/token", response_model=schemas.Token)
async def login():
    token = create_access_token(data={"sub": "demo_user"})
    return {"access_token": token, "token_type": "bearer"}