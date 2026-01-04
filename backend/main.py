"""
AI-Powered Payment Reporting Platform - Backend API
FastAPI application with RAG pipeline for intelligent payment report analysis
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from routes.chat_routes import router as chat_router
from routes.analytics_routes import router as analytics_router
from routes.report_routes import router as report_router
from services.rag_engine import RAGEngine

load_dotenv()

# Global RAG engine instance
rag_engine: RAGEngine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize RAG engine on startup"""
    global rag_engine
    rag_engine = RAGEngine()
    
    # Auto-ingest sample reports if available
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data", "reports")
    if os.path.exists(data_dir):
        for filename in os.listdir(data_dir):
            if filename.endswith('.csv'):
                filepath = os.path.join(data_dir, filename)
                await rag_engine.ingest_document(filepath)
                print(f"Ingested: {filename}")
    
    yield
    
    # Cleanup
    rag_engine = None

app = FastAPI(
    title="AI Payment Reporting Platform",
    description="Intelligent analysis of Visa/Mastercard payment reports using RAG and Generative AI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router, prefix="/api/chat", tags=["Chat"])
app.include_router(analytics_router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(report_router, prefix="/api/reports", tags=["Reports"])

@app.get("/")
async def root():
    return {
        "message": "AI Payment Reporting Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "rag_engine": "initialized" if rag_engine else "not initialized"
    }

def get_rag_engine() -> RAGEngine:
    """Dependency to get RAG engine instance"""
    return rag_engine
