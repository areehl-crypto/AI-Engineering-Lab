"""
LLM client and prompt management for RAG
"""
from typing import Optional, AsyncGenerator
import json

from openai import OpenAI, AsyncOpenAI
from anthropic import Anthropic, AsyncAnthropic

from shared.config import settings
from shared.logging import get_logger

logger = get_logger(__name__)


class PromptTemplates:
    """RAG prompt templates"""

    RAG_SYSTEM = """You are a helpful AI assistant with access to a knowledge base.
Use the provided context to answer questions accurately and cite your sources.
If the context doesn't contain relevant information, say so clearly.
Always be truthful and admit when you're uncertain."""

    RAG_QUERY = """Based on the following context, answer the question.

CONTEXT:
{context}

QUESTION:
{query}

Please provide a detailed answer with citations to the source documents."""

    CITATION_EXTRACTION = """Extract citations from the following response.
Return a JSON object with "citations" array containing document references.

RESPONSE:
{response}

Return only valid JSON."""


class LLMClient:
    """Client for interacting with LLMs"""

    def __init__(self, provider: str = "openai", model: Optional[str] = None):
        self.provider = provider
        self.model = model or settings.default_gpt_model
        
        if provider == "openai":
            self.client = OpenAI(api_key=settings.openai_api_key)
            self.async_client = AsyncOpenAI(api_key=settings.openai_api_key)
        elif provider == "anthropic":
            self.client = Anthropic(api_key=settings.anthropic_api_key)
            self.async_client = AsyncAnthropic(api_key=settings.anthropic_api_key)
        else:
            raise ValueError(f"Unknown provider: {provider}")

    def query(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> tuple[str, dict]:
        """
        Query LLM synchronously
        
        Args:
            prompt: User prompt
            system_message: System message
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
        
        Returns:
            (response text, usage info dict)
        """
        try:
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_message or PromptTemplates.RAG_SYSTEM},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                
                usage_info = {
                    "input_tokens": response.usage.prompt_tokens,
                    "output_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                }
                
                return response.choices[0].message.content, usage_info
            
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=system_message or PromptTemplates.RAG_SYSTEM,
                    messages=[
                        {"role": "user", "content": prompt},
                    ],
                    temperature=temperature,
                )
                
                usage_info = {
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
                }
                
                return response.content[0].text, usage_info
        
        except Exception as e:
            logger.error(f"LLM query failed: {str(e)}")
            raise

    async def query_stream(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> AsyncGenerator[str, None]:
        """
        Stream LLM response asynchronously
        
        Args:
            prompt: User prompt
            system_message: System message
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
        
        Yields:
            Response chunks
        """
        try:
            if self.provider == "openai":
                stream = await self.async_client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_message or PromptTemplates.RAG_SYSTEM},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    stream=True,
                )
                
                async for chunk in stream:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content
            
            elif self.provider == "anthropic":
                stream = await self.async_client.messages.stream(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=system_message or PromptTemplates.RAG_SYSTEM,
                    messages=[
                        {"role": "user", "content": prompt},
                    ],
                    temperature=temperature,
                )
                
                async with stream as s:
                    async for text in s.text_stream:
                        yield text
        
        except Exception as e:
            logger.error(f"LLM stream failed: {str(e)}")
            raise

    @staticmethod
    def build_rag_prompt(query: str, context: str) -> str:
        """
        Build RAG prompt with context
        
        Args:
            query: User query
            context: Retrieved context
        
        Returns:
            Formatted prompt
        """
        return PromptTemplates.RAG_QUERY.format(context=context, query=query)

    @staticmethod
    def extract_citations(response: str) -> list[dict]:
        """
        Extract citations from response
        
        Args:
            response: LLM response
        
        Returns:
            List of citations
        """
        # Simple extraction - in production use the LLM to extract structured citations
        citations = []
        
        # Look for markdown links [text](url)
        import re
        pattern = r'\[([^\]]+)\]\(([^)]+)\)'
        matches = re.findall(pattern, response)
        
        for text, url in matches:
            citations.append({"text": text, "url": url})
        
        return citations
