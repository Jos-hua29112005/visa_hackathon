"""
Report Routes - Report upload and management endpoints
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os
import sys
import aiofiles

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.rag_engine import RAGEngine

router = APIRouter()

# Initialize RAG engine
rag_engine = RAGEngine()

# Data directory
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "reports")

@router.get("/list")
async def list_reports():
    """List all available reports"""
    try:
        # Get ingested documents from RAG engine
        ingested = rag_engine.get_ingested_documents()
        
        # Also scan the data directory
        available_files = []
        if os.path.exists(DATA_DIR):
            for filename in os.listdir(DATA_DIR):
                if filename.endswith(('.csv', '.xlsx', '.xls')):
                    filepath = os.path.join(DATA_DIR, filename)
                    file_info = {
                        "filename": filename,
                        "filepath": filepath,
                        "size_bytes": os.path.getsize(filepath),
                        "ingested": filename in [d['filename'] for d in ingested]
                    }
                    available_files.append(file_info)
        
        return {
            "success": True,
            "reports": available_files,
            "ingested_count": len(ingested),
            "data_directory": DATA_DIR
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_report(file: UploadFile = File(...)):
    """Upload a new report file"""
    # Validate file type
    allowed_extensions = ['.csv', '.xlsx', '.xls']
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Ensure data directory exists
        os.makedirs(DATA_DIR, exist_ok=True)
        
        # Save file
        filepath = os.path.join(DATA_DIR, file.filename)
        async with aiofiles.open(filepath, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Ingest into RAG
        result = await rag_engine.ingest_document(filepath)
        
        return {
            "success": True,
            "message": f"Report '{file.filename}' uploaded and ingested successfully",
            "filename": file.filename,
            "filepath": filepath,
            "chunks_created": result['chunks_created']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ingest/{filename}")
async def ingest_report(filename: str):
    """Ingest an existing report file into the RAG system"""
    filepath = os.path.join(DATA_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"Report '{filename}' not found")
    
    try:
        result = await rag_engine.ingest_document(filepath)
        return {
            "success": True,
            "message": f"Report '{filename}' ingested successfully",
            **result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{filename}")
async def delete_report(filename: str):
    """Delete a report file"""
    filepath = os.path.join(DATA_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"Report '{filename}' not found")
    
    try:
        os.remove(filepath)
        return {
            "success": True,
            "message": f"Report '{filename}' deleted successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/schema/{filename}")
async def get_report_schema(filename: str):
    """Get the schema/columns of a report"""
    import pandas as pd
    
    filepath = os.path.join(DATA_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"Report '{filename}' not found")
    
    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(filepath, nrows=5)
        else:
            df = pd.read_excel(filepath, nrows=5)
        
        schema = []
        for col in df.columns:
            schema.append({
                "name": col,
                "dtype": str(df[col].dtype),
                "sample_values": df[col].head(3).tolist()
            })
        
        return {
            "success": True,
            "filename": filename,
            "row_count": len(pd.read_csv(filepath) if filename.endswith('.csv') else pd.read_excel(filepath)),
            "columns": len(schema),
            "schema": schema
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
