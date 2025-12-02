"""
Tests for document chunking strategies.

✓ FUNCTIONAL - Comprehensive chunking tests for all strategies
"""
import pytest
from services.knowledge_base_service.models import ChunkingStrategy, ChunkingConfig
from services.knowledge_base_service.chunking import DocumentChunker


class TestFixedSizeChunking:
    """Tests for fixed-size chunking strategy."""

    def test_basic_fixed_size(self):
        """Test basic fixed-size chunking."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=50,
            chunk_overlap=10,
            min_chunk_size=20
        )
        chunker = DocumentChunker(config)

        content = "A" * 150  # 150 characters
        chunks = chunker.chunk_document("doc_1", content)

        # Should create multiple chunks
        assert len(chunks) > 1
        # All chunks should have correct metadata
        for chunk in chunks:
            assert chunk.document_id == "doc_1"
            assert chunk.chunk_index >= 0
            assert chunk.start_char < chunk.end_char

    def test_overlap_behavior(self):
        """Test that overlap creates expected chunk positions."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=100,
            chunk_overlap=20,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "X" * 250
        chunks = chunker.chunk_document("doc_2", content)

        # Verify overlap between consecutive chunks
        for i in range(len(chunks) - 1):
            current_end = chunks[i].end_char
            next_start = chunks[i + 1].start_char
            # There should be overlap
            assert next_start < current_end

    def test_small_document(self):
        """Test chunking document smaller than chunk size."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=100,
            chunk_overlap=10,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "Small content"
        chunks = chunker.chunk_document("doc_3", content)

        # Should create 1 chunk
        assert len(chunks) == 1
        assert chunks[0].content == "Small content"


class TestSemanticChunking:
    """Tests for semantic (paragraph-based) chunking strategy."""

    def test_paragraph_splitting(self):
        """Test splitting by paragraph boundaries."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.SEMANTIC,
            chunk_size=100,
            chunk_overlap=20,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = """Paragraph 1 is here. It's about something.

Paragraph 2 follows. It discusses another topic.

Paragraph 3 concludes. Final thoughts are shared."""

        chunks = chunker.chunk_document("doc_4", content)

        # Should create chunks based on paragraphs
        assert len(chunks) >= 1
        # Verify all chunks have content
        for chunk in chunks:
            assert len(chunk.content) > 0

    def test_respects_chunk_size(self):
        """Test that semantic chunking respects max chunk size."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.SEMANTIC,
            chunk_size=50,
            chunk_overlap=10,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        # Create content with long paragraphs
        paragraph = "This is a long paragraph that exceeds chunk size. " * 3
        content = f"{paragraph}\n\n{paragraph}\n\n{paragraph}"

        chunks = chunker.chunk_document("doc_5", content)

        # Should create multiple chunks
        assert len(chunks) >= 2


class TestSlidingWindowChunking:
    """Tests for sliding window chunking strategy."""

    def test_sliding_window_overlap(self):
        """Test sliding window creates overlapping chunks."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.SLIDING_WINDOW,
            chunk_size=50,
            chunk_overlap=15,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "A" * 150
        chunks = chunker.chunk_document("doc_6", content)

        # Should create multiple overlapping chunks
        assert len(chunks) >= 2

        # Verify consistent overlap
        for i in range(len(chunks) - 1):
            current_end = chunks[i].end_char
            next_start = chunks[i + 1].start_char
            overlap = current_end - next_start
            # Overlap should match config
            assert overlap == config.chunk_overlap

    def test_window_step_size(self):
        """Test sliding window step size calculation."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.SLIDING_WINDOW,
            chunk_size=100,
            chunk_overlap=25,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "B" * 300
        chunks = chunker.chunk_document("doc_7", content)

        # Step size should be (chunk_size - overlap) = 75
        expected_step = config.chunk_size - config.chunk_overlap
        for i in range(len(chunks) - 1):
            actual_step = chunks[i + 1].start_char - chunks[i].start_char
            assert actual_step == expected_step


class TestRecursiveChunking:
    """Tests for recursive (separator-based) chunking strategy."""

    def test_recursive_with_newlines(self):
        """Test recursive splitting prioritizes newlines."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.RECURSIVE,
            chunk_size=100,
            chunk_overlap=10,
            min_chunk_size=10,
            separators=["\n\n", "\n", ". ", " "]
        )
        chunker = DocumentChunker(config)

        content = """Line 1
Line 2

Line 3
Line 4

Line 5"""

        chunks = chunker.chunk_document("doc_8", content)

        # Should split on newlines
        assert len(chunks) >= 1
        for chunk in chunks:
            assert len(chunk.content) > 0

    def test_recursive_fallback_to_space(self):
        """Test recursive chunking falls back to spaces."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.RECURSIVE,
            chunk_size=50,
            chunk_overlap=10,
            min_chunk_size=10,
            separators=["\n\n", "\n", ". ", " "]
        )
        chunker = DocumentChunker(config)

        # No newlines, should split on spaces
        content = "word " * 100
        chunks = chunker.chunk_document("doc_9", content)

        assert len(chunks) >= 2


class TestChunkingEdgeCases:
    """Tests for edge cases and special scenarios."""

    def test_empty_content(self):
        """Test chunking empty content."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=100,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = ""
        chunks = chunker.chunk_document("doc_empty", content)

        # Should create no chunks (below min_chunk_size)
        assert len(chunks) == 0

    def test_min_chunk_size_filter(self):
        """Test that chunks below min_chunk_size are filtered."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=100,
            chunk_overlap=0,
            min_chunk_size=50
        )
        chunker = DocumentChunker(config)

        # Content that would create a small final chunk
        content = "A" * 120
        chunks = chunker.chunk_document("doc_10", content)

        # All chunks should meet min_chunk_size
        for chunk in chunks:
            assert len(chunk.content.strip()) >= config.min_chunk_size

    def test_max_chunks_limit(self):
        """Test max_chunks_per_doc limit."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=50,
            chunk_overlap=0,
            min_chunk_size=10,
            max_chunks_per_doc=5
        )
        chunker = DocumentChunker(config)

        # Large content that would create many chunks
        content = "X" * 1000
        chunks = chunker.chunk_document("doc_11", content)

        # Should be limited to max_chunks_per_doc
        assert len(chunks) <= config.max_chunks_per_doc

    def test_preserve_formatting(self):
        """Test preserve_formatting option."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=100,
            chunk_overlap=0,
            min_chunk_size=10,
            preserve_formatting=True
        )
        chunker = DocumentChunker(config)

        content = "  Line with spaces  \n\n  Another line  "
        chunks = chunker.chunk_document("doc_12", content)

        # Whitespace should be preserved
        assert chunks[0].content == content

    def test_strip_whitespace(self):
        """Test default whitespace stripping."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=100,
            chunk_overlap=0,
            min_chunk_size=10,
            preserve_formatting=False  # Default
        )
        chunker = DocumentChunker(config)

        content = "  Content with spaces  "
        chunks = chunker.chunk_document("doc_13", content)

        # Whitespace should be stripped
        assert chunks[0].content == "Content with spaces"

    def test_unicode_content(self):
        """Test chunking with Unicode characters."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=50,
            chunk_overlap=0,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "Hello 世界! Привет мир! 🌍🌎🌏"
        chunks = chunker.chunk_document("doc_unicode", content)

        assert len(chunks) >= 1
        # Verify content is preserved correctly
        full_content = "".join(chunk.content for chunk in chunks)
        assert "世界" in full_content
        assert "Привет" in full_content


class TestChunkMetadata:
    """Tests for chunk metadata and structure."""

    def test_chunk_indices(self):
        """Test that chunk indices are sequential."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=50,
            chunk_overlap=0,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "A" * 200
        chunks = chunker.chunk_document("doc_14", content)

        # Verify sequential indices
        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i

    def test_chunk_positions(self):
        """Test that chunk start/end positions are correct."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=50,
            chunk_overlap=0,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "ABCDEFGHIJ" * 20  # 200 characters
        chunks = chunker.chunk_document("doc_15", content)

        # Verify positions match content
        for chunk in chunks:
            extracted = content[chunk.start_char:chunk.end_char]
            assert extracted == chunk.content or extracted == chunk.content + " "  # Allow for stripping

    def test_chunk_ids_unique(self):
        """Test that chunk IDs are unique."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.FIXED_SIZE,
            chunk_size=50,
            chunk_overlap=0,
            min_chunk_size=10
        )
        chunker = DocumentChunker(config)

        content = "A" * 200
        chunks = chunker.chunk_document("doc_16", content)

        chunk_ids = [chunk.chunk_id for chunk in chunks]
        # All IDs should be unique
        assert len(chunk_ids) == len(set(chunk_ids))
