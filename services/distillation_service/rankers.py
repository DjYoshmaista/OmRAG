"""
Ranking algorithms for retrieval optimization.

Implements BM25, cosine similarity, hybrid ranking, and learned models.
"""

import math
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter
import numpy as np
import structlog

from .config import BM25Config, RankingConfig, RerankingConfig
from shared.utils.python.accelerator import resolve_device


logger = structlog.get_logger()


class BM25Ranker:
    """
    BM25 ranking algorithm for text retrieval.

    BM25 (Best Matching 25) is a probabilistic ranking function used to estimate
    the relevance of documents to a given search query.
    """

    def __init__(self, config: BM25Config):
        self.config = config
        self.k1 = config.k1
        self.b = config.b
        self.epsilon = config.epsilon

        # Corpus statistics
        self.corpus_size = 0
        self.avgdl = 0.0  # Average document length
        self.doc_freqs: Dict[str, int] = {}  # Document frequency per term
        self.idf: Dict[str, float] = {}  # IDF scores per term
        self.doc_lengths: Dict[str, int] = {}

    def fit(self, documents: List[Dict[str, Any]]):
        """
        Fit BM25 on document corpus.

        Args:
            documents: List of documents with 'id' and 'text' fields
        """
        self.corpus_size = len(documents)

        # Tokenize and compute statistics
        doc_lengths = []
        doc_freqs: Dict[str, int] = {}

        for doc in documents:
            doc_id = doc.get("id", "")
            text = doc.get("text", "")
            tokens = self._tokenize(text)

            doc_length = len(tokens)
            doc_lengths.append(doc_length)
            self.doc_lengths[doc_id] = doc_length

            # Count unique terms
            unique_terms = set(tokens)
            for term in unique_terms:
                doc_freqs[term] = doc_freqs.get(term, 0) + 1

        self.avgdl = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0.0
        self.doc_freqs = doc_freqs

        # Compute IDF scores
        self._compute_idf()

        logger.info(
            "BM25 fitted",
            corpus_size=self.corpus_size,
            avgdl=self.avgdl,
            vocab_size=len(self.doc_freqs)
        )

    def _compute_idf(self):
        """Compute IDF scores for all terms."""
        for term, freq in self.doc_freqs.items():
            idf = math.log(
                (self.corpus_size - freq + 0.5) / (freq + 0.5) + 1.0
            )
            self.idf[term] = max(idf, self.epsilon)

    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization (can be enhanced with nltk/spacy)."""
        return text.lower().split()

    def score(self, query: str, document: Dict[str, Any]) -> float:
        """
        Compute BM25 score for query-document pair.

        Args:
            query: Query text
            document: Document dict with 'id' and 'text'

        Returns:
            BM25 relevance score
        """
        doc_id = document.get("id", "")
        doc_text = document.get("text", "")

        query_tokens = self._tokenize(query)
        doc_tokens = self._tokenize(doc_text)

        doc_length = self.doc_lengths.get(doc_id, len(doc_tokens))

        # Term frequencies in document
        term_freqs = Counter(doc_tokens)

        score = 0.0
        for term in query_tokens:
            if term not in self.idf:
                continue

            tf = term_freqs.get(term, 0)
            idf = self.idf[term]

            # BM25 formula
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (
                1 - self.b + self.b * (doc_length / self.avgdl)
            )

            score += idf * (numerator / denominator)

        return score

    def rank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: Optional[int] = None
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Rank documents by BM25 score.

        Args:
            query: Query text
            documents: List of documents
            top_k: Return top K results (None for all)

        Returns:
            List of (document, score) tuples sorted by score descending
        """
        scored_docs = [
            (doc, self.score(query, doc))
            for doc in documents
        ]

        # Sort by score descending
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        if top_k:
            scored_docs = scored_docs[:top_k]

        return scored_docs


class CosineRanker:
    """Cosine similarity ranking using embeddings."""

    def __init__(self):
        pass

    @staticmethod
    def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        vec1_np = np.array(vec1)
        vec2_np = np.array(vec2)

        dot = np.dot(vec1_np, vec2_np)
        norm1 = np.linalg.norm(vec1_np)
        norm2 = np.linalg.norm(vec2_np)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot / (norm1 * norm2))

    def rank(
        self,
        query_embedding: List[float],
        documents: List[Dict[str, Any]],
        top_k: Optional[int] = None
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Rank documents by cosine similarity.

        Args:
            query_embedding: Query embedding vector
            documents: List of documents with 'embedding' field
            top_k: Return top K results

        Returns:
            List of (document, score) tuples sorted by score descending
        """
        scored_docs = []

        for doc in documents:
            doc_embedding = doc.get("embedding", [])
            if not doc_embedding:
                continue

            score = self.cosine_similarity(query_embedding, doc_embedding)
            scored_docs.append((doc, score))

        # Sort by score descending
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        if top_k:
            scored_docs = scored_docs[:top_k]

        return scored_docs


class HybridRanker:
    """
    Hybrid ranking combining BM25 and cosine similarity.

    Uses weighted combination of scores normalized to [0, 1].
    """

    def __init__(self, config: RankingConfig):
        self.config = config
        self.bm25_ranker = None
        self.cosine_ranker = CosineRanker()

    def set_bm25_ranker(self, bm25_ranker: BM25Ranker):
        """Set BM25 ranker (must be fitted)."""
        self.bm25_ranker = bm25_ranker

    def rank(
        self,
        query: str,
        query_embedding: List[float],
        documents: List[Dict[str, Any]],
        top_k: Optional[int] = None
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Rank documents using hybrid approach.

        Args:
            query: Query text
            query_embedding: Query embedding
            documents: Documents with 'text' and 'embedding' fields
            top_k: Return top K results

        Returns:
            List of (document, score) tuples sorted by score descending
        """
        # Get BM25 scores
        if self.bm25_ranker:
            bm25_scores = {
                doc.get("id"): score
                for doc, score in self.bm25_ranker.rank(query, documents)
            }
        else:
            bm25_scores = {doc.get("id"): 0.0 for doc in documents}

        # Get cosine scores
        cosine_scores = {
            doc.get("id"): score
            for doc, score in self.cosine_ranker.rank(query_embedding, documents)
        }

        # Normalize scores if requested
        if self.config.normalize_scores:
            bm25_scores = self._normalize_scores(bm25_scores)
            cosine_scores = self._normalize_scores(cosine_scores)

        # Combine scores
        scored_docs = []
        for doc in documents:
            doc_id = doc.get("id")
            bm25_score = bm25_scores.get(doc_id, 0.0)
            cosine_score = cosine_scores.get(doc_id, 0.0)

            hybrid_score = (
                self.config.bm25_weight * bm25_score +
                self.config.cosine_weight * cosine_score
            )

            scored_docs.append((doc, hybrid_score))

        # Sort by score descending
        scored_docs.sort(key=lambda x: x[1], reverse=True)

        if top_k:
            scored_docs = scored_docs[:top_k]

        return scored_docs

    def _normalize_scores(self, scores: Dict[str, float]) -> Dict[str, float]:
        """Normalize scores to [0, 1] range."""
        if not scores:
            return scores

        values = list(scores.values())
        min_val = min(values)
        max_val = max(values)

        if max_val == min_val:
            return {k: 1.0 for k in scores}

        return {
            k: (v - min_val) / (max_val - min_val)
            for k, v in scores.items()
        }


class CrossEncoderReranker:
    """
    Reranking using cross-encoder models.

    Cross-encoders jointly encode query and document for more accurate
    relevance scoring but are more computationally expensive.
    """

    def __init__(self, config: RerankingConfig):
        self.config = config
        self.model = None
        self.loaded = False

    async def load_model(self):
        """Load cross-encoder model."""
        if self.loaded:
            return

        try:
            from sentence_transformers import CrossEncoder

            device = resolve_device(self.config.device, logger=logger)
            self.model = CrossEncoder(
                self.config.model_name,
                device=device
            )
            self.loaded = True

            logger.info(
                "Cross-encoder loaded",
                model=self.config.model_name,
                device=device
            )
        except Exception as e:
            logger.error("Failed to load cross-encoder", error=str(e))
            raise

    async def rerank(
        self,
        query: str,
        documents: List[Tuple[Dict[str, Any], float]],
        top_k: Optional[int] = None
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Rerank documents using cross-encoder.

        Args:
            query: Query text
            documents: List of (document, initial_score) tuples
            top_k: Return top K after reranking

        Returns:
            List of (document, rerank_score) tuples sorted by new scores
        """
        if not self.loaded:
            await self.load_model()

        # Take top candidates for reranking
        candidates = documents[:self.config.top_k_for_rerank]

        # Prepare query-document pairs
        pairs = []
        docs = []
        for doc, _ in candidates:
            text = doc.get("text", doc.get("description", ""))
            pairs.append([query, text])
            docs.append(doc)

        # Score with cross-encoder
        scores = self.model.predict(
            pairs,
            batch_size=self.config.batch_size,
            show_progress_bar=False
        )

        # Combine documents with new scores
        reranked = list(zip(docs, scores))
        reranked.sort(key=lambda x: x[1], reverse=True)

        if top_k:
            reranked = reranked[:top_k]

        return reranked


class FeatureExtractor:
    """Extract features for learning-to-rank models."""

    @staticmethod
    def extract_features(
        query: str,
        document: Dict[str, Any],
        cosine_score: float,
        bm25_score: float
    ) -> Dict[str, float]:
        """
        Extract ranking features.

        Features include:
        - Similarity scores (cosine, BM25)
        - Length features (query, document)
        - Term overlap
        - Position features
        """
        query_tokens = query.lower().split()
        doc_text = document.get("text", "")
        doc_tokens = doc_text.lower().split()

        # Term overlap
        query_set = set(query_tokens)
        doc_set = set(doc_tokens)
        overlap = len(query_set & doc_set)

        features = {
            "cosine_similarity": cosine_score,
            "bm25_score": bm25_score,
            "query_length": len(query_tokens),
            "doc_length": len(doc_tokens),
            "term_overlap": overlap,
            "term_overlap_ratio": overlap / len(query_set) if query_set else 0.0,
            "query_coverage": overlap / len(query_set) if query_set else 0.0,
            "doc_coverage": overlap / len(doc_set) if doc_set else 0.0,
        }

        return features
