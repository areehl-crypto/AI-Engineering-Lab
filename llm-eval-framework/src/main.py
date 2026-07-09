"""
Main FastAPI application for LLM Evaluation Framework
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from llm_eval_framework.src import routes
from shared_ai_sdk.config import settings
from shared_ai_sdk.database import init_db
from shared_ai_sdk.logging import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    logger.info("Initializing LLM Evaluation Framework...")
    init_db()
    yield
    logger.info("Shutting down LLM Evaluation Framework")


app = FastAPI(
    title="LLM Evaluation Framework",
    description="Compare and evaluate multiple LLM models with comprehensive metrics",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router)


@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "service": "evaluation-framework", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
