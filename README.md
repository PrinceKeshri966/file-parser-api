# File Parser CRUD API with Progress Tracking

A robust backend application built with FastAPI that supports uploading, storing, parsing, and retrieving files with real-time progress tracking. The API supports CSV, Excel, and PDF files with asynchronous processing.

## 🚀 Features

- **File Upload with Progress Tracking**: Upload large files with real-time progress monitoring
- **Asynchronous File Processing**: Non-blocking file parsing with background tasks
- **Multi-format Support**: CSV, Excel (.xlsx, .xls), and PDF file parsing
- **JWT Authentication**: Secure API endpoints with token-based authentication
- **RESTful CRUD Operations**: Complete file management capabilities
- **Database Persistence**: PostgreSQL for reliable data storage
- **Production Ready**: Docker support with proper error handling and logging

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL
- **Authentication**: JWT with bcrypt
- **File Parsing**: pandas, openpyxl, PyPDF2
- **Background Tasks**: FastAPI BackgroundTasks
- **Testing**: pytest
- **Containerization**: Docker & docker-compose

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

## 🔧 Installation & Setup

### Option 1: Docker Setup (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd file-parser-api
```

2. **Start the application**
```bash
docker-compose up --build
```

3. **Access the API**
- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Option 2: Local Development Setup

1. **Clone and setup virtual environment**
```bash
git clone <repository-url>
cd file-parser-api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup PostgreSQL**
```bash
# Create database
createdb fileparser

# Set environment variable
export DATABASE_URL="postgresql://username:password@localhost/fileparser"
```

4. **Run the application**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🔐 Authentication

All API endpoints (except `/auth/token`) require JWT authentication.

### Get Access Token
```bash
curl -X POST "http://localhost:8000/api/v1/auth/token" \
  -H "Content-Type: application/json"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Using the Token
Include the token in the Authorization header:
```bash
Authorization: Bearer <your_access_token>
```

## 📚 API Documentation

### 1. File Upload

**Endpoint:** `POST /api/v1/files`

Upload a file for processing.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/files" \
  -H "Authorization: Bearer <token>" \
  -F "file=@sample.csv"
```

**Response:**
```json
{
  "file_id": "123e4567-e89b-12d3-a456-426614174000",
  "filename": "sample.csv",
  "status": "uploading",
  "message": "File uploaded successfully. Processing started."
}
```

**Status Values:**
- `uploading`: File is being uploaded
- `processing`: File is being parsed
- `ready`: File is processed and content is available
- `failed`: Processing failed

### 2. File Upload Progress

**Endpoint:** `GET /api/v1/files/{file_id}/progress`

Get real-time upload/processing progress.

**Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/files/{file_id}/progress" \
  -H "Authorization: Bearer <token>"
```

**Response (Processing):**
```json
{
  "file_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "processing",
  "progress": 75.0
}
```

**Response (Complete):**
```json
{
  "file_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "ready",
  "progress": 100.0
}
```

### 3. Get File Content

**Endpoint:** `GET /api/v1/files/{file_id}`

Retrieve parsed file content.

**Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/files/{file_id}" \
  -H "Authorization: Bearer <token>"
```

**Response (Ready):**
```json
{
  "file_id": "123e4567-e89b-12d3-a456-426614174000",
  "filename": "sample.csv",
  "status": "ready",
  "content": {
    "type": "csv",
    "rows": 1000,
    "columns": ["name", "age", "city"],
    "data": [
      {"name": "John", "age": 30, "city": "NYC"},
      {"name": "Jane", "age": 25, "city": "LA"}
    ]
  }
}
```

**Response (Processing):**
```json
{
  "file_id": "123e4567-e89b-12d3-a456-426614174000",
  "filename": "sample.csv",
  "status": "processing",
  "message": "File upload or processing in progress. Please try again later."
}
```

### 4. List Files

**Endpoint:** `GET /api/v1/files`

Get list of all uploaded files with metadata.

**Request:**
```bash
curl -X GET "http://localhost:8000/api/v1/files?skip=0&limit=10" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "files": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "filename": "sample.csv",
      "status": "ready",
      "file_size": 2048,
      "created_at": "2024-01-15T10:30:00Z"
    }
  ],
  "total": 1
}
```

### 5. Delete File

**Endpoint:** `DELETE /api/v1/files/{file_id}`

Remove uploaded file and its parsed content.

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/v1/files/{file_id}" \
  -H "Authorization: Bearer <token>"
```

**Response:**
```json
{
  "message": "File deleted successfully"
}
```

## 📁 Supported File Formats

### CSV Files
- **Extensions**: `.csv
