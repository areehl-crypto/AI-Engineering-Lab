"""
FastAPI routes for RAG system
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel

from projects.production_rag.src.models import (
    Document, DocumentChunk, Conversation, ConversationMessage
)
from projects.production_rag.src.embeddings import get_embedding_service
from projects.production_rag.src.chunking import DocumentChunker, TextCleaner
from projects.production_rag.src.retrieval import HybridRetriever
from projects.production_rag.src.llm import LLMClient, PromptTemplates
from shared.database import get_db
from shared.auth import get_current_user
from shared.utils import generate_id, paginate_query
from shared.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1")


# ============= Schemas =============

class DocumentUploadResponse(BaseModel):
    id: str
    title: str
    chunk_count: int
    character_count: int


class DocumentListResponse(BaseModel):
    id: str
    title: str
    created_at: str
    chunk_count: int


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class SearchResult(BaseModel):
    chunk_id: str
    document_title: str
    content: str
    score: float


class ChatRequest(BaseModel):
    query: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    response: str
    tokens_used: int
    cost: float
    sources: List[dict]


# ============= Document Management =============

@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Upload and process a document"""
    try:
        # Read file
        content = await file.read()
        text = content.decode("utf-8", errors="ignore")
        
        # Clean text
        text = TextCleaner.clean(text)
        
        # Create document
        doc_id = generate_id("doc")
        doc = Document(
            id=doc_id,
            title=file.filename or "Untitled",
            file_name=file.filename,
            file_size_bytes=len(content),
            mime_type=file.content_type,
            content=text,
            metadata={"uploaded_by": user_id},
        )
        db.add(doc)
        db.commit()
        
        # Chunk document
        chunker = DocumentChunker()
        chunks = chunker.chunk_text(text)
        
        # Generate embeddings
        embedding_service = get_embedding_service()
        embeddings = embedding_service.embed_texts(chunks)
        
        # Store chunks
        chunk_count = 0
        for i, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
            chunk = DocumentChunk(
                id=generate_id("chunk"),
                document_id=doc_id,
                chunk_index=i,
                content=chunk_text,
                embedding=embedding,
                embedding_model="sentence-transformers/all-MiniLM-L6-v2",
                token_count=len(chunk_text.split()),
            )
            db.add(chunk)
            chunk_count += 1
        
        db.commit()
        
        logger.info(f"Document uploaded: {file.filename}, chunks: {chunk_count}")
        
        return DocumentUploadResponse(
            id=doc_id,
            title=file.filename,
            chunk_count=chunk_count,
            character_count=len(text),
        )
    
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/documents", response_model=dict)
async def list_documents(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """List uploaded documents"""
    query = db.query(Document).order_by(Document.created_at.desc())
    docs, pagination = paginate_query(query, skip, limit)
    
    results = []
    for doc in docs:
        chunk_count = db.query(DocumentChunk).filter(
            DocumentChunk.document_id == doc.id
        ).count()
        
        results.append(DocumentListResponse(
            id=doc.id,
            title=doc.title,
            created_at=doc.created_at.isoformat(),
            chunk_count=chunk_count,
        ))
    
    return {
        "documents": results,
        **pagination,
    }


@router.delete("/documents/{doc_id}")
async def delete_document(
    doc_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Delete document and associated chunks"""
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete chunks
    db.query(DocumentChunk).filter(DocumentChunk.document_id == doc_id).delete()
    
    # Delete document
    db.delete(doc)
    db.commit()
    
    logger.info(f"Document deleted: {doc_id}")
    return {"success": True}


# ============= Search =============

@router.post("/search", response_model=dict)
async def search(
    request: SearchRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Hybrid search in documents"""
    retriever = HybridRetriever(db)
    results = retriever.retrieve(request.query, request.top_k)
    
    return {
        "query": request.query,
        "result_count": len(results),
        "results": [
            SearchResult(
                chunk_id=r.chunk_id,
                document_title=r.document_title,
                content=r.content[:500],  # Truncate for API response
                score=r.combined_score,
            ).dict()
            for r in results
        ],
    }


# ============= Chat & RAG =============

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user),
):
    """Chat with RAG system"""
    try:
        # Get or create conversation
        if request.conversation_id:
            conv = db.query(Conversation).filter(
                Conversation.id == request.conversation_id
            ).first()
            if not conv:
                raise HTTPException(status_code=404, detail="Conversation not found")
        else:
            conv = Conversation(
                id=generate_id("conv"),
                user_id=user_id,
                title=request.query[:50],
            )
            db.add(conv)
            db.commit()
        
        # Retrieve context
        retriever = HybridRetriever(db)
        retrieval_results = retriever.retrieve(request.query, top_k=5)
        
        # Build context
        context = "\n\n".join([
            f"[Document: {r.document_title}]\n{r.content}"
            for r in retrieval_results
        ])
        
        # Generate response
        llm_client = LLMClient(provider="openai")
        prompt = llm_client.build_rag_prompt(request.query, context)
        
        response, usage = llm_client.query(
            prompt=prompt,
            system_message=PromptTemplates.RAG_SYSTEM,
            max_tokens=1000,
        )
        
        # Store message
        msg = ConversationMessage(
            id=generate_id("msg"),
            conversation_id=conv.id,
            role="assistant",
            content=response,
            input_tokens=usage["input_tokens"],
            output_tokens=usage["output_tokens"],
            cost=0.0,  # Calculate based on model
            retrieved_chunks=[r.chunk_id for r in retrieval_results],
        )
        db.add(msg)
        db.commit()
        
        logger.info(f"Chat completed: {usage['total_tokens']} tokens")
        
        return ChatResponse(
            conversation_id=conv.id,
            message_id=msg.id,
            response=response,
            tokens_used=usage["total_tokens"],
            cost=0.0,
            sources=[
                {
                    "document_id": r.document_id,
                    "document_title": r.document_title,
                    "score": r.combined_score,
                }
                for r in retrieval_results
            ],
        )
    
    except Exception as e:
        logger.error(f"Chat failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
