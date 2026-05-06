import logging
import sys
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.rag_system import RAGSystem
from config import CORS_ORIGINS, PORT, DEBUG

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG System API",
    description="AI-powered RAG system with document ingestion and Q&A",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG system
rag_system = None


@app.on_event("startup")
async def startup_event():
    global rag_system
    try:
        logger.info("Starting up RAG System...")
        rag_system = RAGSystem()
        logger.info("RAG System initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize RAG System: {e}")
        raise


# Pydantic models
class QueryRequest(BaseModel):
    question: str
    k: int = 5


class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]
    context_used: int
    retrieval_count: int
    error: Optional[str] = None


class DocumentInfo(BaseModel):
    document_name: str
    chunks_created: int
    vectors_added: int
    images_extracted: int
    pages: int


class DocumentClearRequest(BaseModel):
    documents: List[str]


class SystemInfo(BaseModel):
    embedding_model: dict
    llm_model: dict
    vector_store: dict


# API Routes

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "RAG System API is running",
        "version": "1.0.0"
    }


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and ingest a PDF document"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        # Save uploaded file
        upload_dir = Path("data/documents")
        upload_dir.mkdir(parents=True, exist_ok=True)
        file_path = upload_dir / file.filename

        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)

        logger.info(f"File uploaded: {file.filename}")

        # Ingest document
        result = rag_system.ingest_document(str(file_path), file.filename)

        return result

    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/query")
async def query_documents(query_request: QueryRequest) -> QueryResponse:
    """Query the RAG system"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        result = rag_system.query(
            query_request.question,
            k=query_request.k
        )
        return result

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/system/info")
async def get_system_info() -> SystemInfo:
    """Get system information"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        return rag_system.get_system_info()
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/vector-store/stats")
async def get_vector_store_stats():
    """Get vector store statistics"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        return rag_system.vector_store.get_stats()
    except Exception as e:
        logger.error(f"Error getting vector store stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/vector-store/clear")
async def clear_vector_store():
    """Clear the vector store"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        result = rag_system.clear_vector_store()
        return result
    except Exception as e:
        logger.error(f"Error clearing vector store: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents/list")
async def list_documents():
    """List uploaded documents"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        upload_dir = Path("data/documents")
        documents = []
        if upload_dir.exists():
            documents = [f.name for f in upload_dir.iterdir() if f.is_file()]
        return {"documents": documents}
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/vector-store/clear-documents")
async def clear_documents(request: DocumentClearRequest):
    """Clear vectors for selected documents only"""
    if rag_system is None:
        raise HTTPException(status_code=500, detail="RAG system not initialized")

    try:
        result = rag_system.clear_documents(request.documents)
        return result
    except Exception as e:
        logger.error(f"Error clearing document vectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=DEBUG,
        log_level="info"
    )
