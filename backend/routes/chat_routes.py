"""
Chat Routes - Natural language query endpoints for AI chatbot
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import json
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.rag_engine import RAGEngine
from services.llm_service import LLMService

router = APIRouter()

# Initialize services
llm_service = None
rag_engine = None

def get_services():
    global llm_service, rag_engine
    if llm_service is None:
        try:
            llm_service = LLMService()
        except ValueError as e:
            pass  # API key not set, will handle in endpoints
    if rag_engine is None:
        rag_engine = RAGEngine()
    return llm_service, rag_engine

class ChatMessage(BaseModel):
    content: str
    role: str = "user"

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[Dict[str, str]]] = None
    stream: bool = False

class ChatResponse(BaseModel):
    response: str
    sources: Optional[List[Dict[str, Any]]] = None
    success: bool = True

# In-memory chat history (would be Redis/DB in production)
chat_sessions: Dict[str, List[Dict[str, str]]] = {}

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process a natural language query about payment reports"""
    llm, rag = get_services()
    
    if llm is None:
        # Return a helpful response even without LLM
        return ChatResponse(
            response="I'm currently unable to connect to the AI service. Please ensure GOOGLE_API_KEY is set in your environment. In the meantime, you can explore the analytics endpoints for data insights.",
            sources=None,
            success=False
        )
    
    try:
        # Search for relevant context
        search_results = await rag.search(request.message, n_results=5)
        
        # Build context from search results
        context_parts = []
        sources = []
        for result in search_results:
            context_parts.append(result['content'])
            sources.append({
                "filename": result['metadata'].get('filename', 'Unknown'),
                "type": result['metadata'].get('chunk_type', 'data'),
                "relevance": round(1 - result['distance'], 3)
            })
        
        context = "\n\n".join(context_parts)
        
        # Generate response
        result = await llm.generate_response(
            query=request.message,
            context=context,
            chat_history=request.history
        )
        
        return ChatResponse(
            response=result['response'],
            sources=sources,
            success=result['success']
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """Stream a response for real-time chat experience"""
    llm, rag = get_services()
    
    if llm is None:
        async def error_generator():
            yield "data: " + json.dumps({"error": "LLM service not configured"}) + "\n\n"
        return StreamingResponse(error_generator(), media_type="text/event-stream")
    
    try:
        # Get context
        search_results = await rag.search(request.message, n_results=5)
        context = "\n\n".join([r['content'] for r in search_results])
        
        async def generate():
            async for chunk in llm.generate_stream(
                query=request.message,
                context=context,
                chat_history=request.history
            ):
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            yield f"data: {json.dumps({'done': True})}\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
    
    except Exception as e:
        async def error_generator():
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        return StreamingResponse(error_generator(), media_type="text/event-stream")

@router.get("/suggestions")
async def get_suggestions():
    """Get suggested questions based on available reports"""
    _, rag = get_services()
    
    docs = rag.get_ingested_documents()
    
    suggestions = [
        "What is the overall authorization approval rate?",
        "Show me the breakdown of transactions by card scheme",
        "What are the top decline reasons?",
        "Compare Visa vs Mastercard settlement amounts",
        "What are the total interchange fees collected?",
        "Which merchants have the highest transaction volume?"
    ]
    
    # Add report-specific suggestions
    for doc in docs:
        filename = doc['filename']
        if 'authorization' in filename.lower():
            suggestions.extend([
                "What was the decline rate for the last period?",
                "Show me high-value declined transactions"
            ])
        elif 'settlement' in filename.lower():
            suggestions.extend([
                "What is the total net settlement amount?",
                "Break down fees by card scheme"
            ])
        elif 'clearing' in filename.lower():
            suggestions.extend([
                "Show pending clearing transactions",
                "What are the interchange rates by merchant category?"
            ])
    
    return {"suggestions": list(set(suggestions))[:10]}

@router.post("/insights")
async def generate_insights():
    """Generate AI-powered insights from all reports"""
    llm, rag = get_services()
    
    if llm is None:
        return {"success": False, "error": "LLM service not configured"}
    
    try:
        # Get summaries from all documents
        docs = rag.get_ingested_documents()
        summaries = []
        
        for doc in docs:
            search_results = await rag.search(f"summary of {doc['filename']}", n_results=2)
            for result in search_results:
                if result['metadata'].get('chunk_type') == 'summary':
                    summaries.append(result['content'])
        
        if not summaries:
            return {"success": False, "error": "No report data available for insights"}
        
        combined_summary = "\n\n".join(summaries)
        insights = await llm.generate_insights(combined_summary)
        
        return insights
    
    except Exception as e:
        return {"success": False, "error": str(e)}
