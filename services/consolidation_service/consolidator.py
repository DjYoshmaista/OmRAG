"""
Episode consolidation logic with clustering and principle synthesis.
"""
import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from datetime import datetime, timedelta
import httpx
import structlog
from shared.utils.python import AsyncCircuitBreaker, CircuitOpenError
from config import ServiceConfig

logger = structlog.get_logger()

class EpisodeClusterer:
    """
    Clusters similar episodes using embedding-based similarity.

    Supports multiple clustering algorithms:
    - HDBSCAN: Density-based clustering (finds arbitrary-shaped clusters)
    - K-means: Partition-based clustering (fixed K clusters)
    - DBSCAN: Density-based with epsilon parameter
    """

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.clustering_config = config.clustering

    def cluster_episodes(
        self,
        episodes: List[Dict[str, Any]],
        embeddings: np.ndarray
    ) -> Dict[int, List[Dict[str, Any]]]:
        """
        Cluster episodes by embedding similarity.

        Args:
            episodes: List of episode dictionaries
            embeddings: Numpy array of embeddings (N x D)

        Returns:
            Dictionary mapping cluster_id -> list of episodes
        """
        if len(episodes) == 0:
            return {}

        if len(episodes) < self.clustering_config.min_cluster_size:
            logger.warning(
                "Too few episodes for clustering",
                count=len(episodes),
                min_required=self.clustering_config.min_cluster_size
            )
            return {0: episodes}  # Single cluster

        # Select clustering algorithm
        if self.clustering_config.algorithm == "hdbscan":
            labels = self._cluster_hdbscan(embeddings)
        elif self.clustering_config.algorithm == "kmeans":
            labels = self._cluster_kmeans(embeddings)
        elif self.clustering_config.algorithm == "dbscan":
            labels = self._cluster_dbscan(embeddings)
        else:
            raise ValueError(f"Unknown clustering algorithm: {self.clustering_config.algorithm}")

        # Group episodes by cluster label
        clusters = {}
        for episode, label in zip(episodes, labels):
            if label == -1:  # Noise (unclustered)
                continue
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(episode)

        # Filter small clusters
        filtered_clusters = {
            label: eps
            for label, eps in clusters.items()
            if len(eps) >= self.clustering_config.min_cluster_size
        }

        logger.info(
            "Clustering completed",
            total_episodes=len(episodes),
            num_clusters=len(filtered_clusters),
            clustered_episodes=sum(len(eps) for eps in filtered_clusters.values())
        )

        return filtered_clusters

    def _cluster_hdbscan(self, embeddings: np.ndarray) -> np.ndarray:
        """HDBSCAN clustering."""
        try:
            import hdbscan
        except ImportError:
            logger.warning("HDBSCAN not installed, falling back to DBSCAN")
            return self._cluster_dbscan(embeddings)

        clusterer = hdbscan.HDBSCAN(
            min_cluster_size=self.clustering_config.min_cluster_size,
            min_samples=self.clustering_config.min_samples,
            metric='euclidean'
        )

        labels = clusterer.fit_predict(embeddings)
        return labels

    def _cluster_kmeans(self, embeddings: np.ndarray) -> np.ndarray:
        """K-means clustering."""
        from sklearn.cluster import KMeans

        # Estimate K based on dataset size
        n_samples = len(embeddings)
        k = min(
            int(np.sqrt(n_samples / 2)),
            self.clustering_config.max_clusters
        )
        k = max(k, 2)  # At least 2 clusters

        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(embeddings)

        return labels

    def _cluster_dbscan(self, embeddings: np.ndarray) -> np.ndarray:
        """DBSCAN clustering."""
        from sklearn.cluster import DBSCAN

        # Estimate epsilon from similarity threshold
        # High similarity (0.75) → small epsilon (e.g., 0.5)
        eps = 1.0 - self.clustering_config.similarity_threshold

        dbscan = DBSCAN(
            eps=eps,
            min_samples=self.clustering_config.min_samples,
            metric='euclidean'
        )

        labels = dbscan.fit_predict(embeddings)
        return labels


class PrincipleSynthesizer:
    """
    Synthesizes principles from episode clusters using LLM.

    Takes a cluster of similar episodes and generates an abstracted
    principle that captures the common pattern.
    """

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.llm_config = config.llm
        self.http_client = httpx.AsyncClient(timeout=config.llm.timeout)
        self.breaker = AsyncCircuitBreaker(
            failure_threshold=3,
            recovery_timeout=20.0,
            success_threshold=1,
            expected_exceptions=(httpx.HTTPError, httpx.RequestError),
        )
        self.retry_attempts = 3
        self.retry_backoff_seconds = 0.2

    async def close(self):
        """Close HTTP client."""
        await self.http_client.aclose()

    async def synthesize_principle(
        self,
        cluster_episodes: List[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        """
        Generate a principle from a cluster of episodes.

        Args:
            cluster_episodes: List of similar episodes

        Returns:
            Principle dictionary or None if synthesis fails
        """
        if len(cluster_episodes) == 0:
            return None

        # Build prompt from episodes
        prompt = self._build_synthesis_prompt(cluster_episodes)

        # Call LLM
        try:
            principle_text = await self._call_llm_with_resilience(prompt)

        except Exception as e:
            logger.error("LLM synthesis failed", error=str(e))
            # Fallback to template
            principle_text = self._template_synthesis(cluster_episodes)

        # Parse principle from LLM output
        principle = self._parse_principle(principle_text, cluster_episodes)

        return principle

    def _build_synthesis_prompt(self, episodes: List[Dict[str, Any]]) -> str:
        """Build LLM prompt for principle synthesis."""
        episode_summaries = []

        for i, ep in enumerate(episodes[:10]):  # Limit to 10 for token budget
            problem = ep.get("problem", {})
            outcome = ep.get("outcome", {})

            summary = f"""
Episode {i+1}:
- Problem: {problem.get('description', 'N/A')}
- Category: {problem.get('category', 'N/A')}
- Domain: {problem.get('domain', 'N/A')}
- Success: {outcome.get('success', False)}
- Result: {outcome.get('result', 'N/A')[:200]}
"""
            episode_summaries.append(summary.strip())

        prompt = f"""You are an expert at identifying patterns in task execution data.

Below are {len(episodes)} similar task execution episodes. Your job is to:
1. Identify the common pattern across these episodes
2. Extract a reusable principle or strategy
3. Describe when this principle applies
4. Provide implementation steps

Episodes:
{chr(10).join(episode_summaries)}

Generate a principle in the following JSON format:
{{
  "name": "Brief, descriptive name for the principle",
  "description": "Detailed description of the pattern and strategy",
  "category": "Category (e.g., coding, debugging, research)",
  "domain": "Domain (e.g., python, web, data)",
  "applicable_conditions": ["Condition 1", "Condition 2", ...],
  "implementation_steps": ["Step 1", "Step 2", ...],
  "confidence": 0.0-1.0 (how confident you are in this principle)
}}

Respond with ONLY the JSON, no additional text.
"""

        return prompt

    async def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API."""
        from openai import AsyncOpenAI

        client = AsyncOpenAI(
            api_key=self.llm_config.api_key,
            base_url=self.llm_config.api_base if self.llm_config.api_base else None
        )

        response = await client.chat.completions.create(
            model=self.llm_config.model,
            messages=[
                {"role": "system", "content": "You are an expert at extracting patterns from data."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=self.llm_config.max_tokens,
            temperature=self.llm_config.temperature
        )

        return response.choices[0].message.content

    async def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic API."""
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=self.llm_config.api_key)

        message = await client.messages.create(
            model=self.llm_config.model,
            max_tokens=self.llm_config.max_tokens,
            temperature=self.llm_config.temperature,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return message.content[0].text

    async def _call_llm_with_resilience(self, prompt: str) -> str:
        """Wrap LLM provider calls with circuit breaker and retry."""
        async def do_call():
            if self.llm_config.provider == "openai":
                return await self._call_openai(prompt)
            if self.llm_config.provider == "anthropic":
                return await self._call_anthropic(prompt)
            # Fallback to template when provider is template or unknown
            return self._template_synthesis([])

        last_error: Optional[Exception] = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                return await self.breaker.call(do_call)
            except CircuitOpenError:
                raise
            except Exception as exc:
                last_error = exc
                if attempt == self.retry_attempts:
                    break
                backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                logger.warning(
                    "llm_synthesis_retry",
                    attempt=attempt,
                    max_attempts=self.retry_attempts,
                    backoff=backoff,
                    provider=self.llm_config.provider,
                    error=str(exc),
                )
                await asyncio.sleep(backoff)

        if last_error:
            raise last_error
        raise RuntimeError("LLM synthesis retries exhausted unexpectedly")

    def _template_synthesis(self, episodes: List[Dict[str, Any]]) -> str:
        """Fallback template-based synthesis."""
        # Extract common attributes
        categories = [ep.get("problem", {}).get("category") for ep in episodes]
        domains = [ep.get("problem", {}).get("domain") for ep in episodes]

        most_common_category = max(set(categories), key=categories.count) if categories else "unknown"
        most_common_domain = max(set(domains), key=domains.count) if domains else "unknown"

        success_rate = sum(1 for ep in episodes if ep.get("outcome", {}).get("success")) / len(episodes)

        principle_json = {
            "name": f"{most_common_category.capitalize()} Pattern",
            "description": f"Common pattern found in {len(episodes)} similar {most_common_category} tasks in {most_common_domain} domain. Success rate: {success_rate:.0%}",
            "category": most_common_category,
            "domain": most_common_domain,
            "applicable_conditions": [
                f"Task category is {most_common_category}",
                f"Domain is {most_common_domain}"
            ],
            "implementation_steps": [
                "Analyze problem requirements",
                "Apply domain-specific knowledge",
                "Execute solution steps",
                "Validate results"
            ],
            "confidence": 0.6  # Lower confidence for template
        }

        import json
        return json.dumps(principle_json)

    def _parse_principle(
        self,
        llm_output: str,
        source_episodes: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Parse LLM output into principle dictionary."""
        import json
        import re

        # Extract JSON from output (in case LLM added extra text)
        json_match = re.search(r'\{.*\}', llm_output, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
        else:
            json_str = llm_output

        try:
            parsed = json.loads(json_str)
        except json.JSONDecodeError as e:
            logger.error("Failed to parse LLM output as JSON", error=str(e))
            # Return template-based principle
            return self._parse_principle(
                self._template_synthesis(source_episodes),
                source_episodes
            )

        # Add metadata
        principle = {
            "id": f"principle_{datetime.utcnow().timestamp()}",
            "created_at": datetime.utcnow().isoformat(),
            "source_episode_ids": [ep.get("id") for ep in source_episodes],
            "usage_count": 0,
            "success_count": 0,
            **parsed
        }

        return principle


class Consolidator:
    """
    Main consolidation orchestrator.

    Coordinates the consolidation process:
    1. Fetch episodes from Episodic Memory
    2. Cluster similar episodes
    3. Synthesize principles from clusters
    4. Store principles in Semantic Memory
    """

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.clusterer = EpisodeClusterer(config)
        self.synthesizer = PrincipleSynthesizer(config)
        self.http_client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        """Cleanup resources."""
        await self.synthesizer.close()
        await self.http_client.aclose()

    async def consolidate(
        self,
        time_window_hours: Optional[int] = 24,
        max_episodes: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Run consolidation process.

        Args:
            time_window_hours: Only consolidate episodes from last N hours
            max_episodes: Maximum episodes to process

        Returns:
            Consolidation results dictionary
        """
        logger.info("Starting consolidation", time_window=time_window_hours)

        # Step 1: Fetch episodes
        episodes = await self._fetch_episodes(time_window_hours, max_episodes)

        if len(episodes) < self.config.scheduling.min_episodes:
            logger.info(
                "Not enough episodes for consolidation",
                count=len(episodes),
                min_required=self.config.scheduling.min_episodes
            )
            return {
                "success": True,
                "message": "Insufficient episodes",
                "episodes_fetched": len(episodes),
                "principles_generated": 0
            }

        # Step 2: Extract embeddings
        embeddings = np.array([ep.get("embedding", []) for ep in episodes])

        # Step 3: Cluster episodes
        clusters = self.clusterer.cluster_episodes(episodes, embeddings)

        # Step 4: Synthesize principles
        principles = []
        for cluster_id, cluster_episodes in clusters.items():
            logger.info(
                "Synthesizing principle",
                cluster_id=cluster_id,
                episode_count=len(cluster_episodes)
            )

            principle = await self.synthesizer.synthesize_principle(cluster_episodes)
            if principle:
                principles.append(principle)

        # Step 5: Store principles
        stored_count = 0
        for principle in principles:
            success = await self._store_principle(principle)
            if success:
                stored_count += 1

        logger.info(
            "Consolidation completed",
            episodes_processed=len(episodes),
            clusters_found=len(clusters),
            principles_generated=len(principles),
            principles_stored=stored_count
        )

        return {
            "success": True,
            "episodes_fetched": len(episodes),
            "clusters_found": len(clusters),
            "principles_generated": len(principles),
            "principles_stored": stored_count,
            "cluster_sizes": {k: len(v) for k, v in clusters.items()}
        }

    async def _fetch_episodes(
        self,
        time_window_hours: Optional[int],
        max_episodes: Optional[int]
    ) -> List[Dict[str, Any]]:
        """Fetch episodes from Episodic Memory service."""
        url = f"{self.config.memory_services.episodic_memory_url}/list"

        params = {
            "limit": max_episodes or self.config.scheduling.max_episodes_per_run
        }

        if time_window_hours:
            cutoff_time = datetime.utcnow() - timedelta(hours=time_window_hours)
            params["created_after"] = cutoff_time.isoformat()

        try:
            response = await self.http_client.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            episodes = data.get("episodes", [])
            return episodes
        except Exception as e:
            logger.error("Failed to fetch episodes", error=str(e))
            return []

    async def _store_principle(self, principle: Dict[str, Any]) -> bool:
        """Store principle in Semantic Memory service."""
        url = f"{self.config.memory_services.semantic_memory_url}/store"

        try:
            response = await self.http_client.post(
                url,
                json={"principle": principle}
            )
            response.raise_for_status()
            return True
        except Exception as e:
            logger.error("Failed to store principle", error=str(e), principle_id=principle.get("id"))
            return False
