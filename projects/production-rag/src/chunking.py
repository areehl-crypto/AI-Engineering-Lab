"""
Document chunking strategies
"""
from typing import List
from dataclasses import dataclass

from shared.config import settings
from shared.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ChunkConfig:
    """Configuration for chunking"""
    chunk_size: int = settings.chunk_size
    overlap: int = settings.chunk_overlap
    separator: str = "\n\n"


class DocumentChunker:
    """Split documents into chunks for embedding and retrieval"""

    def __init__(self, config: ChunkConfig = None):
        self.config = config or ChunkConfig()

    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to split
        
        Returns:
            List of chunks
        """
        if not text or len(text) == 0:
            return []

        # Split by separator first
        paragraphs = text.split(self.config.separator)
        
        chunks = []
        current_chunk = ""
        
        for paragraph in paragraphs:
            # If adding this paragraph would exceed chunk size, start a new chunk
            if len(current_chunk) + len(paragraph) > self.config.chunk_size and current_chunk:
                # Save current chunk and start new one with overlap
                chunks.append(current_chunk)
                
                # Calculate overlap - keep last part of current chunk
                overlap_text = current_chunk[-self.config.overlap:] if len(current_chunk) >= self.config.overlap else current_chunk
                current_chunk = overlap_text + self.config.separator + paragraph
            else:
                if current_chunk:
                    current_chunk += self.config.separator + paragraph
                else:
                    current_chunk = paragraph
        
        # Add final chunk
        if current_chunk:
            chunks.append(current_chunk)

        logger.info(f"Split text into {len(chunks)} chunks (size: {self.config.chunk_size}, overlap: {self.config.overlap})")
        return chunks

    def chunk_by_token_count(self, text: str, tokens_per_chunk: int = 512) -> List[str]:
        """
        Split text into chunks by approximate token count
        (Simple estimation: ~4 chars per token)
        
        Args:
            text: Text to split
            tokens_per_chunk: Target tokens per chunk
        
        Returns:
            List of chunks
        """
        chars_per_token = 4
        chars_per_chunk = tokens_per_chunk * chars_per_token
        
        config = ChunkConfig(
            chunk_size=chars_per_chunk,
            overlap=int(chars_per_chunk * 0.2)
        )
        
        chunker = DocumentChunker(config)
        return chunker.chunk_text(text)

    def chunk_paragraphs(self, text: str) -> List[str]:
        """
        Split by paragraphs (double newlines) as chunks
        
        Args:
            text: Text to split
        
        Returns:
            List of paragraph chunks
        """
        paragraphs = text.split("\n\n")
        return [p.strip() for p in paragraphs if p.strip()]


class TextCleaner:
    """Clean and preprocess text"""

    @staticmethod
    def clean(text: str) -> str:
        """
        Clean text for processing
        
        Args:
            text: Raw text
        
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = " ".join(text.split())
        
        # Remove control characters
        text = "".join(c for c in text if ord(c) >= 32 or c in "\n\t\r")
        
        return text

    @staticmethod
    def extract_metadata(text: str) -> dict:
        """
        Extract basic metadata from text
        
        Args:
            text: Text to analyze
        
        Returns:
            Metadata dict
        """
        lines = text.split("\n")
        
        return {
            "line_count": len(lines),
            "character_count": len(text),
            "word_count": len(text.split()),
            "has_code": any(line.strip().startswith(">") for line in lines[:5]),
            "language": "unknown",
        }
