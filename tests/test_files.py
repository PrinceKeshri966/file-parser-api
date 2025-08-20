import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import tempfile
import os

from app.main import app
from app.database import get_db, Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture
def auth_headers():
    response = client.post("/api/v1/auth/token")
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_upload_csv(auth_headers):
    csv_data = "name,age\nJohn,30\nJane,25"
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_data)
        f.flush()
        
        with open(f.name, 'rb') as file:
            response = client.post(
                "/api/v1/files",
                files={"file": ("test.csv", file, "text/csv")},
                headers=auth_headers
            )
    
    assert response.status_code == 200
    data = response.json()
    assert "file_id" in data
    os.unlink(f.name)

def test_get_progress(auth_headers):
    csv_data = "name,age\nTest,25"
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write(csv_data)
        f.flush()
        
        with open(f.name, 'rb') as file:
            upload_resp = client.post(
                "/api/v1/files", 
                files={"file": ("test.csv", file, "text/csv")},
                headers=auth_headers
            )
    
    file_id = upload_resp.json()["file_id"]
    
    response = client.get(f"/api/v1/files/{file_id}/progress", headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert data["file_id"] == file_id
    assert "status" in data
    
    os.unlink(f.name)

def test_list_files(auth_headers):
    response = client.get("/api/v1/files", headers=auth_headers)
    assert response.status_code == 200
    
    data = response.json()
    assert "files" in data
    assert "total" in data

def test_auth_required():
    response = client.get("/api/v1/files")
    assert response.status_code == 403