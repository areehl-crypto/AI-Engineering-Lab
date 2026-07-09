"""
GitHub PR Reviewer service
"""
from typing import Dict, List, Optional, Tuple
import json
import base64
from dataclasses import dataclass

from github import Github, GithubException
from sqlalchemy.orm import Session

from ai_pr_reviewer.src.models import PullRequest, CodeReview
from production_rag.src.retrieval import HybridRetriever
from production_rag.src.llm import LLMClient, PromptTemplates
from shared_ai_sdk.config import settings
from shared_ai_sdk.logging import get_logger
from shared_ai_sdk.utils import generate_id

logger = get_logger(__name__)


@dataclass
class ReviewIssue:
    """Code review issue"""
    type: str  # bug, security, performance, maintainability, test
    severity: str  # critical, high, medium, low
    line: str
    message: str
    suggestion: str
    confidence: float


class GitHubPRFetcher:
    """Fetch PR information from GitHub"""

    def __init__(self, token: str = settings.github_token):
        self.github = Github(token)

    def get_pr_diff(self, repo_name: str, pr_number: int) -> str:
        """
        Get the diff for a PR
        
        Args:
            repo_name: Repository name (owner/repo)
            pr_number: PR number
        
        Returns:
            Unified diff
        """
        try:
            repo = self.github.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            # Get files changed
            diff_text = ""
            for file in pr.get_files():
                diff_text += f"File: {file.filename}\n"
                diff_text += f"Patch:\n{file.patch}\n\n" if file.patch else ""
            
            return diff_text
        except GithubException as e:
            logger.error(f"Failed to fetch PR: {str(e)}")
            raise

    def get_repo_context(self, repo_name: str) -> Dict[str, str]:
        """Get repository context files"""
        try:
            repo = self.github.get_repo(repo_name)
            context = {}
            
            # Get README
            try:
                readme = repo.get_contents("README.md")
                context["readme"] = base64.b64decode(readme.content).decode()
            except:
                pass
            
            # Get architecture docs if present
            try:
                arch = repo.get_contents("docs/architecture.md")
                context["architecture"] = base64.b64decode(arch.content).decode()
            except:
                pass
            
            return context
        except GithubException as e:
            logger.error(f"Failed to fetch repo context: {str(e)}")
            return {}

    def post_review_comment(
        self,
        repo_name: str,
        pr_number: int,
        comment: str,
    ) -> bool:
        """Post review as comment on PR"""
        try:
            repo = self.github.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            pr.create_issue_comment(comment)
            return True
        except GithubException as e:
            logger.error(f"Failed to post comment: {str(e)}")
            return False


class CodeReviewService:
    """Generate AI code reviews"""

    def __init__(self, db: Session):
        self.db = db
        self.retriever = HybridRetriever(db)
        self.gh_fetcher = GitHubPRFetcher()
        self.llm = LLMClient(provider="openai")

    async def review_pr(
        self,
        repo_name: str,
        pr_number: int,
    ) -> Dict:
        """
        Review a pull request
        
        Args:
            repo_name: Repository name
            pr_number: PR number
        
        Returns:
            Review results
        """
        try:
            # Fetch PR diff
            diff = self.gh_fetcher.get_pr_diff(repo_name, pr_number)
            
            # Get repository context
            repo_context = self.gh_fetcher.get_repo_context(repo_name)
            
            # Retrieve related code using RAG
            # Query about the changes
            context_query = f"code review for {diff[:200]}"
            retrieved_context = self.retriever.retrieve(context_query, top_k=3)
            
            # Build review prompt
            review_prompt = self._build_review_prompt(
                diff,
                repo_context,
                retrieved_context,
            )
            
            # Generate review
