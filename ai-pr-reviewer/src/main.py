"""Main app for AI PR Reviewer"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_pr_reviewer.src import routes
from shared_ai_sdk.config import settings
from shared_ai_sdk.database import init_db
from shared_ai_sdk.logging import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing AI PR Reviewer...")
    init_db()
    yield
    logger.info("Shutting down AI PR Reviewer")


app = FastAPI(
    title="AI Pull Request Reviewer",
    description="AI-powered GitHub PR analysis with context awareness",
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
    return {"status": "healthy", "service": "pr-reviewer", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
