import os
import shutil
from pathlib import Path
from fastapi import UploadFile
import uuid

UPLOAD_DIR = "uploads"
Path(UPLOAD_DIR).mkdir(exist_ok=True)

async def save_file(file: UploadFile):
    file_id = str(uuid.uuid4())
    ext = Path(file.filename).suffix
    file_path = f"{UPLOAD_DIR}/{file_id}{ext}"
    
    with open(file_path, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            f.write(chunk)
    
    return file_id, file_path

def remove_file(file_path: str):
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
    except:
        pass
    return False