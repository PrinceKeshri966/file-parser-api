import pandas as pd
import json
import PyPDF2
from pathlib import Path
import asyncio

async def parse_file(file_path: str, file_id: str):
    await asyncio.sleep(2)  # simulate processing time
    
    ext = Path(file_path).suffix.lower()
    
    try:
        if ext == '.csv':
            return parse_csv(file_path)
        elif ext in ['.xlsx', '.xls']:
            return parse_excel(file_path)
        elif ext == '.pdf':
            return parse_pdf(file_path)
        else:
            return {"error": "Unsupported format"}
    except Exception as e:
        return {"error": f"Parse failed: {str(e)}"}

def parse_csv(file_path: str):
    df = pd.read_csv(file_path)
    return {
        "type": "csv",
        "rows": len(df),
        "columns": list(df.columns),
        "data": df.head(100).to_dict(orient="records")
    }

def parse_excel(file_path: str):
    df = pd.read_excel(file_path)
    return {
        "type": "excel", 
        "rows": len(df),
        "columns": list(df.columns),
        "data": df.head(100).to_dict(orient="records")
    }

def parse_pdf(file_path: str):
    with open(file_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        content = []
        
        for i, page in enumerate(reader.pages[:10]):
            content.append({
                "page": i + 1,
                "text": page.extract_text()
            })
        
        return {
            "type": "pdf",
            "total_pages": len(reader.pages),
            "content": content
        }