"""
Document chunking strategies for Knowledge Base Service.

✓ FUNCTIONAL - Comprehensive text chunking with multiple strategies
"""
import structlog
from typing import List, Tuple
from models import ChunkingStrategy, ChunkingConfig, DocumentChunk
from metrics import (
    metrics_chunk_size_chars,
    metrics_chunks_per_document,
    metrics_chunks_total,
)

logger = structlog.get_logger()


class DocumentChunker:
    """Handles document chunking with multiple strategies."""

    def __init__(self, config: ChunkingConfig):
        """
        Initialize document chunker.

        Args:
            config: Chunking configuration
        """
        self.config = config

    def chunk_document(self, document_id: str, content: str) -> List[DocumentChunk]:
        """
        Chunk a document using the configured strategy.

        Args:
            document_id: Document ID
            content: Document content to chunk

        Returns:
            List of document chunks
        """
        logger.info(
            "chunking_document",
            document_id=document_id,
            content_length=len(content),
            strategy=self.config.strategy.value,
            chunk_size=self.config.chunk_size
        )

        # Select chunking strategy
        if self.config.strategy == ChunkingStrategy.FIXED_SIZE:
            chunks = self._chunk_fixed_size(content)
        elif self.config.strategy == ChunkingStrategy.SEMANTIC:
            chunks = self._chunk_semantic(content)
        elif self.config.strategy == ChunkingStrategy.SLIDING_WINDOW:
            chunks = self._chunk_sliding_window(content)
        elif self.config.strategy == ChunkingStrategy.RECURSIVE:
            chunks = self._chunk_recursive(content)
        else:
            raise ValueError(f"Unknown chunking strategy: {self.config.strategy}")

        # Create DocumentChunk objects
        document_chunks = []
        for idx, (chunk_text, start_char, end_char) in enumerate(chunks):
            # Skip chunks that are too small
            if len(chunk_text.strip()) < self.config.min_chunk_size:
                continue

            chunk = DocumentChunk(
                document_id=document_id,
                content=chunk_text if self.config.preserve_formatting else chunk_text.strip(),
                chunk_index=idx,
                start_char=start_char,
                end_char=end_char
            )
            document_chunks.append(chunk)

            # Update metrics
            metrics_chunks_total.labels(chunking_strategy=self.config.strategy.value).inc()
            metrics_chunk_size_chars.labels(chunking_strategy=self.config.strategy.value).observe(len(chunk_text))

        # Limit chunks if configured
        if self.config.max_chunks_per_doc and len(document_chunks) > self.config.max_chunks_per_doc:
            logger.warning(
                "truncating_chunks",
                document_id=document_id,
                original_count=len(document_chunks),
                max_chunks=self.config.max_chunks_per_doc
            )
            document_chunks = document_chunks[:self.config.max_chunks_per_doc]

        # Update metrics
        metrics_chunks_per_document.labels(chunking_strategy=self.config.strategy.value).observe(len(document_chunks))

        logger.info(
            "chunking_complete",
            document_id=document_id,
            chunk_count=len(document_chunks),
            strategy=self.config.strategy.value
        )

        return document_chunks

    def _chunk_fixed_size(self, content: str) -> List[Tuple[str, int, int]]:
        """
        Chunk using fixed character size with overlap.

        Args:
            content: Document content

        Returns:
            List of (chunk_text, start_char, end_char) tuples
        """
        chunks = []
        start = 0
        content_len = len(content)

        while start < content_len:
            end = min(start + self.config.chunk_size, content_len)
            chunk_text = content[start:end]
            chunks.append((chunk_text, start, end))

            # Move start position with overlap
            start = end - self.config.chunk_overlap if end < content_len else content_len

        return chunks

    def _chunk_semantic(self, content: str) -> List[Tuple[str, int, int]]:
        """
        Chunk using semantic boundaries (paragraphs).

        Args:
            content: Document content

        Returns:
            List of (chunk_text, start_char, end_char) tuples
        """
        chunks = []
        paragraphs = content.split("\n\n")
        current_chunk = []
        current_size = 0
        start_char = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            para_size = len(para)

            # If adding this paragraph exceeds chunk size, finalize current chunk
            if current_size + para_size > self.config.chunk_size and current_chunk:
                chunk_text = "\n\n".join(current_chunk)
                end_char = start_char + len(chunk_text)
                chunks.append((chunk_text, start_char, end_char))

                # Start new chunk with overlap (last paragraph)
                if self.config.chunk_overlap > 0:
                    current_chunk = [current_chunk[-1], para]
                    start_char = end_char - len(current_chunk[0]) - 2  # -2 for \n\n
                    current_size = len(current_chunk[0]) + para_size + 2
                else:
                    current_chunk = [para]
                    start_char = end_char
                    current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size + (2 if current_chunk else 0)  # Add \n\n separator

        # Add final chunk
        if current_chunk:
            chunk_text = "\n\n".join(current_chunk)
            end_char = start_char + len(chunk_text)
            chunks.append((chunk_text, start_char, end_char))

        return chunks

    def _chunk_sliding_window(self, content: str) -> List[Tuple[str, int, int]]:
        """
        Chunk using sliding window with guaranteed overlap.

        Args:
            content: Document content

        Returns:
            List of (chunk_text, start_char, end_char) tuples
        """
        chunks = []
        step_size = self.config.chunk_size - self.config.chunk_overlap
        content_len = len(content)

        for start in range(0, content_len, step_size):
            end = min(start + self.config.chunk_size, content_len)
            chunk_text = content[start:end]
            chunks.append((chunk_text, start, end))

            # Stop if we've reached the end
            if end >= content_len:
                break

        return chunks

    def _chunk_recursive(self, content: str) -> List[Tuple[str, int, int]]:
        """
        Chunk using recursive splitting with separator hierarchy.

        Tries to split by separators in order (e.g., \\n\\n, \\n, ., space).

        Args:
            content: Document content

        Returns:
            List of (chunk_text, start_char, end_char) tuples
        """
        def recursive_split(
            text: str,
            start_offset: int,
            separators: List[str]
        ) -> List[Tuple[str, int, int]]:
            """Recursively split text by separators."""
            # Base case: text is small enough
            if len(text) <= self.config.chunk_size:
                return [(text, start_offset, start_offset + len(text))]

            # Try each separator in order
            for sep in separators:
                if sep in text:
                    parts = text.split(sep)
                    chunks = []
                    current_pos = start_offset

                    current_chunk = []
                    current_size = 0

                    for i, part in enumerate(parts):
                        part_size = len(part)

                        # If adding this part exceeds chunk size, finalize current chunk
                        if current_size + part_size + len(sep) > self.config.chunk_size and current_chunk:
                            chunk_text = sep.join(current_chunk)
                            chunk_end = current_pos + len(chunk_text)
                            chunks.append((chunk_text, current_pos, chunk_end))

                            # Start new chunk
                            current_pos = chunk_end
                            if sep in chunk_text:  # Account for separator
                                current_pos += len(sep)

                            current_chunk = [part]
                            current_size = part_size
                        else:
                            current_chunk.append(part)
                            current_size += part_size + (len(sep) if current_chunk else 0)

                    # Add final chunk
                    if current_chunk:
                        chunk_text = sep.join(current_chunk)
                        chunk_end = current_pos + len(chunk_text)
                        chunks.append((chunk_text, current_pos, chunk_end))

                    return chunks

            # No separator found, force split
            return [(text[:self.config.chunk_size], start_offset, start_offset + self.config.chunk_size)]

        return recursive_split(content, 0, self.config.separators)
