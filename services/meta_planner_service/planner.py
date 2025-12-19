"""
Meta-Planner Core

Generates execution plans by retrieving relevant episodes and principles,
grounding plans in past experience, and using LLM to synthesize strategies.
"""

import json
import httpx
import structlog
import asyncio
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

try:
    from services.meta_planner_service.config import ServiceConfig
except ModuleNotFoundError:
    import os, sys
    sys.path.append(os.path.dirname(__file__))
    from config import ServiceConfig  # type: ignore

from shared.utils.python import AsyncCircuitBreaker, CircuitOpenError, ERROR_TOTAL

logger = structlog.get_logger()


@dataclass
class SubTask:
    """A single step in an execution plan."""

    description: str
    tool: str
    parameters: Dict[str, Any]
    expected_output: str
    timeout: float = 30.0
    retry_count: int = 3


@dataclass
class Plan:
    """Complete execution plan."""

    problem: str
    strategy: str
    subtasks: List[SubTask]
    estimated_duration: float
    confidence: float
    grounding_context: Dict[str, Any]
    metadata: Dict[str, Any]


class MemoryRetriever:
    """Retrieves relevant episodes and principles from memory services."""

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.client = httpx.AsyncClient(timeout=30.0)
        self.breaker = AsyncCircuitBreaker(
            failure_threshold=3,
            recovery_timeout=30.0,
            success_threshold=1,
            expected_exceptions=(httpx.HTTPError, httpx.RequestError),
            on_state_change=self._on_breaker_state_change,
            on_failure=self._on_breaker_failure,
        )
        # Simple retry policy for transient retrieval errors
        self.retry_attempts = 3
        self.retry_backoff_seconds = 0.2

    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()

    async def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        """Send HTTP request protected by circuit breaker."""

        async def do_request():
            return await self.client.request(method, url, **kwargs)

        last_error: Optional[Exception] = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                return await self.breaker.call(do_request)
            except CircuitOpenError as e:
                # Respect circuit breaker open state immediately
                raise e
            except Exception as e:
                last_error = e
                if attempt == self.retry_attempts:
                    break
                backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                logger.warning(
                    "memory_retriever_retry",
                    attempt=attempt,
                    max_attempts=self.retry_attempts,
                    backoff=backoff,
                    url=url,
                    error=str(e),
                )
                await asyncio.sleep(backoff)
        # Exhausted retries
        if last_error:
            raise last_error
        raise RuntimeError("MemoryRetriever retry loop exited without response")

    async def retrieve_episodes(
        self,
        query: str,
        top_k: int = 5,
        filter_params: Optional[Dict[str, Any]] = None,
        auth_header: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve similar episodes from Episodic Memory."""
        try:
            url = f"{self.config.memory.episodic_memory_url}/episodes/search"

            request_data = {
                "query": query,
                "top_k": top_k
            }

            if filter_params:
                request_data["filter"] = filter_params

            request_kwargs: Dict[str, Any] = {"json": request_data}
            if auth_header:
                request_kwargs["headers"] = {"Authorization": auth_header}

            response = await self._request("POST", url, **request_kwargs)
            response.raise_for_status()

            data = response.json()
            episodes = data.get("results", [])

            logger.info(
                "retrieved_episodes",
                count=len(episodes),
                query=query
            )

            return episodes

        except CircuitOpenError:
            logger.warning(
                "retrieved_episodes_circuit_open",
                query=query,
            )
            ERROR_TOTAL.labels(
                service="meta-planner",
                error_type="planner_circuit_open",
                severity="warning",
            ).inc()
            return []
        except Exception as e:
            logger.error(
                "failed_to_retrieve_episodes",
                error=str(e),
                query=query
            )
            ERROR_TOTAL.labels(
                service="meta-planner",
                error_type="planner_retrieve_episode_error",
                severity="error",
            ).inc()
            return []

    async def retrieve_principles(
        self,
        query: str,
        top_k: int = 3,
        filter_params: Optional[Dict[str, Any]] = None,
        auth_header: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant principles from Semantic Memory."""
        try:
            url = f"{self.config.memory.semantic_memory_url}/principles/search"

            request_data = {
                "query": query,
                "top_k": top_k
            }

            if filter_params:
                request_data["filter"] = filter_params

            request_kwargs: Dict[str, Any] = {"json": request_data}
            if auth_header:
                request_kwargs["headers"] = {"Authorization": auth_header}

            response = await self._request("POST", url, **request_kwargs)
            response.raise_for_status()

            data = response.json()
            principles = data.get("results", [])

            logger.info(
                "retrieved_principles",
                count=len(principles),
                query=query
            )

            return principles

        except CircuitOpenError:
            logger.warning(
                "retrieved_principles_circuit_open",
                query=query,
            )
            ERROR_TOTAL.labels(
                service="meta-planner",
                error_type="planner_circuit_open",
                severity="warning",
            ).inc()
            return []
        except Exception as e:
            logger.error(
                "failed_to_retrieve_principles",
                error=str(e),
                query=query
            )
            ERROR_TOTAL.labels(
                service="meta-planner",
                error_type="planner_retrieve_principle_error",
                severity="error",
            ).inc()
            return []

    def _on_breaker_state_change(self, old: str, new: str):
        logger.info("planner_breaker_state_change", old_state=old, new_state=new)

    def _on_breaker_failure(self, exc: Exception):
        ERROR_TOTAL.labels(
            service="meta-planner",
            error_type="planner_breaker_failure",
            severity="error",
        ).inc()

    async def rank_results(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        algorithm: str = "hybrid",
        auth_header: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Rank results using Distillation Service."""
        if not self.config.planning.use_distillation:
            return documents

        try:
            url = f"{self.config.memory.distillation_url}/rank"

            headers = {"Authorization": auth_header} if auth_header else None
            response = await self.client.post(
                url,
                json={
                    "query": query,
                    "documents": documents,
                    "algorithm": algorithm,
                    "rerank": True
                },
                headers=headers,
            )
            response.raise_for_status()

            data = response.json()
            ranked = data.get("results", [])

            logger.info(
                "ranked_results",
                count=len(ranked),
                algorithm=algorithm
            )

            return ranked

        except Exception as e:
            logger.warning(
                "failed_to_rank_results",
                error=str(e),
                fallback="using_original_order"
            )
            return documents


class PlanGenerator:
    """Generates execution plans using LLM with retrieved context."""

    def __init__(self, config: ServiceConfig):
        self.config = config

    def _build_prompt(
        self,
        problem: str,
        episodes: List[Dict[str, Any]],
        principles: List[Dict[str, Any]]
    ) -> str:
        """Build LLM prompt with retrieved context."""

        prompt_parts = [
            "# Task: Generate an Execution Plan",
            "",
            f"## Problem Description",
            problem,
            ""
        ]

        # Add principles if available
        if principles:
            prompt_parts.append("## Relevant Principles (General Strategies)")
            for i, principle in enumerate(principles, 1):
                principle_data = principle.get("principle", {})
                prompt_parts.extend([
                    f"\n### Principle {i}:",
                    f"**Title**: {principle_data.get('title', 'N/A')}",
                    f"**Description**: {principle_data.get('description', 'N/A')}",
                    f"**When to Apply**: {principle_data.get('when_to_apply', 'N/A')}",
                    ""
                ])

        # Add episodes if available
        if episodes:
            prompt_parts.append("## Similar Past Episodes (For Context)")
            for i, episode in enumerate(episodes, 1):
                episode_data = episode.get("episode", {})
                problem_data = episode_data.get("problem", {})
                outcome_data = episode_data.get("outcome", {})
                plan_data = episode_data.get("plan", {})

                prompt_parts.extend([
                    f"\n### Episode {i}:",
                    f"**Problem**: {problem_data.get('description', 'N/A')}",
                    f"**Strategy Used**: {plan_data.get('strategy', 'N/A')}",
                    f"**Outcome**: {'Success' if outcome_data.get('success') else 'Failure'}",
                    f"**Result**: {outcome_data.get('result', 'N/A')}",
                    ""
                ])

        # Add instructions
        prompt_parts.extend([
            "",
            "## Instructions",
            "",
            "Based on the problem description, relevant principles, and similar past episodes,",
            "generate a detailed execution plan as a JSON object with the following structure:",
            "",
            "```json",
            "{",
            '  "strategy": "High-level approach description",',
            '  "subtasks": [',
            "    {",
            '      "description": "What to do",',
            '      "tool": "Tool name (e.g., file_read, web_search, code_execute)",',
            '      "parameters": {"key": "value"},',
            '      "expected_output": "What result to expect",',
            '      "timeout": 30.0,',
            '      "retry_count": 3',
            "    }",
            "  ],",
            '  "estimated_duration": 120.0,',
            '  "confidence": 0.85',
            "}",
            "```",
            "",
            "Requirements:",
            f"- Maximum {self.config.planning.max_subtasks} subtasks",
            "- Confidence score between 0.0 and 1.0",
            "- Estimated duration in seconds",
            "- Each subtask must specify a tool and parameters",
            "- Learn from the successful episodes and apply relevant principles",
            "",
            "Return ONLY the JSON object, no additional text."
        ])

        return "\n".join(prompt_parts)

    async def _call_openai(self, prompt: str) -> Dict[str, Any]:
        """Call OpenAI API for plan generation."""
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=self.config.llm.api_key)

        try:
            response = await client.chat.completions.create(
                model=self.config.llm.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert task planner. Generate detailed execution plans in JSON format."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=self.config.llm.max_tokens,
                temperature=self.config.llm.temperature,
                timeout=self.config.llm.timeout
            )

            content = response.choices[0].message.content
            return self._parse_plan_json(content)

        except Exception as e:
            logger.error("openai_api_error", error=str(e))
            raise

    async def _call_anthropic(self, prompt: str) -> Dict[str, Any]:
        """Call Anthropic API for plan generation."""
        try:
            import anthropic

            client = anthropic.AsyncAnthropic(api_key=self.config.llm.api_key)

            response = await client.messages.create(
                model=self.config.llm.model,
                max_tokens=self.config.llm.max_tokens,
                temperature=self.config.llm.temperature,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            content = response.content[0].text
            return self._parse_plan_json(content)

        except Exception as e:
            logger.error("anthropic_api_error", error=str(e))
            raise

    def _template_plan(self, problem: str, episodes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate template-based plan (fallback, no LLM)."""

        # Extract strategy from most similar successful episode
        strategy = "Execute task step by step"
        if episodes:
            for episode in episodes:
                episode_data = episode.get("episode", {})
                outcome = episode_data.get("outcome", {})
                if outcome.get("success"):
                    plan_data = episode_data.get("plan", {})
                    strategy = plan_data.get("strategy", strategy)
                    break

        return {
            "strategy": strategy,
            "subtasks": [
                {
                    "description": f"Analyze problem: {problem[:100]}",
                    "tool": "analyze",
                    "parameters": {"problem": problem},
                    "expected_output": "Problem analysis",
                    "timeout": 30.0,
                    "retry_count": 3
                },
                {
                    "description": "Execute solution",
                    "tool": "execute",
                    "parameters": {},
                    "expected_output": "Solution result",
                    "timeout": 60.0,
                    "retry_count": 3
                },
                {
                    "description": "Verify results",
                    "tool": "verify",
                    "parameters": {},
                    "expected_output": "Verification status",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 120.0,
            "confidence": 0.5
        }

    def _parse_plan_json(self, content: str) -> Dict[str, Any]:
        """Parse JSON from LLM response."""
        # Extract JSON from markdown code blocks if present
        content = content.strip()

        if "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            content = content[start:end].strip()
        elif "```" in content:
            start = content.find("```") + 3
            end = content.find("```", start)
            content = content[start:end].strip()

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error("failed_to_parse_plan_json", error=str(e), content=content[:200])
            raise ValueError(f"Invalid JSON in LLM response: {e}")

    async def generate_plan(
        self,
        problem: str,
        episodes: List[Dict[str, Any]],
        principles: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate execution plan using LLM."""

        prompt = self._build_prompt(problem, episodes, principles)

        logger.info(
            "generating_plan",
            provider=self.config.llm.provider,
            episodes_count=len(episodes),
            principles_count=len(principles)
        )

        try:
            if self.config.llm.provider == "openai":
                plan_data = await self._call_openai(prompt)
            elif self.config.llm.provider == "anthropic":
                plan_data = await self._call_anthropic(prompt)
            elif self.config.llm.provider == "template":
                plan_data = self._template_plan(problem, episodes)
            else:
                raise ValueError(f"Unknown LLM provider: {self.config.llm.provider}")

            logger.info(
                "plan_generated",
                subtasks_count=len(plan_data.get("subtasks", [])),
                confidence=plan_data.get("confidence", 0.0)
            )

            return plan_data

        except Exception as e:
            logger.warning(
                "plan_generation_failed",
                error=str(e),
                fallback="using_template"
            )
            # Fallback to template
            return self._template_plan(problem, episodes)


class PlanGrounder:
    """Validates and grounds plans in reality."""

    def __init__(self, config: ServiceConfig):
        self.config = config

    def ground_plan(self, plan_data: Dict[str, Any], problem: str) -> Dict[str, Any]:
        """Validate and adjust plan based on constraints."""

        subtasks = plan_data.get("subtasks", [])
        original_subtask_count = len(subtasks)

        # Enforce max subtasks limit
        subtasks_were_truncated = False
        if len(subtasks) > self.config.planning.max_subtasks:
            logger.warning(
                "plan_exceeds_max_subtasks",
                count=len(subtasks),
                max_allowed=self.config.planning.max_subtasks
            )
            subtasks = subtasks[:self.config.planning.max_subtasks]
            plan_data["subtasks"] = subtasks
            subtasks_were_truncated = True

        # Enforce minimum confidence
        confidence = plan_data.get("confidence", 0.0)
        if confidence < self.config.planning.min_confidence:
            logger.warning(
                "plan_low_confidence",
                confidence=confidence,
                threshold=self.config.planning.min_confidence
            )

        # Validate subtask structure
        for i, subtask in enumerate(subtasks):
            if not isinstance(subtask, dict):
                continue

            # Ensure required fields
            if "description" not in subtask:
                subtask["description"] = f"Step {i+1}"
            if "tool" not in subtask:
                subtask["tool"] = "execute"
            if "parameters" not in subtask:
                subtask["parameters"] = {}
            if "expected_output" not in subtask:
                subtask["expected_output"] = "Result"
            if "timeout" not in subtask:
                subtask["timeout"] = 30.0
            if "retry_count" not in subtask:
                subtask["retry_count"] = 3

        # Add grounding metadata
        grounding_context = {
            "grounded": self.config.planning.grounding_enabled,
            "adjustments": {
                "subtasks_truncated": subtasks_were_truncated,
                "low_confidence": confidence < self.config.planning.min_confidence
            }
        }

        return grounding_context


class MetaPlanner:
    """Main meta-planner orchestrator."""

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.retriever = MemoryRetriever(config)
        self.generator = PlanGenerator(config)
        self.grounder = PlanGrounder(config)

    async def close(self):
        """Close resources."""
        await self.retriever.close()

    async def create_plan(
        self,
        problem: str,
        domain: Optional[str] = None,
        category: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        auth_header: Optional[str] = None,
    ) -> Plan:
        """Create execution plan for a problem."""

        logger.info(
            "creating_plan",
            problem=problem[:100],
            domain=domain,
            category=category
        )

        # Step 1: Retrieve relevant episodes
        episodes = []
        if self.config.planning.retrieve_episodes:
            filter_params = {}
            if domain:
                filter_params["domain"] = domain
            if category:
                filter_params["category"] = category

            episodes = await self.retriever.retrieve_episodes(
                query=problem,
                top_k=self.config.planning.episodes_top_k,
                filter_params=filter_params if filter_params else None,
                auth_header=auth_header,
            )

        # Step 2: Retrieve relevant principles
        principles = []
        if self.config.planning.retrieve_principles:
            filter_params = {}
            if domain:
                filter_params["domain"] = domain
            if category:
                filter_params["category"] = category

            principles = await self.retriever.retrieve_principles(
                query=problem,
                top_k=self.config.planning.principles_top_k,
                filter_params=filter_params if filter_params else None,
                auth_header=auth_header,
            )

        # Step 3: Rank retrieved context (optional)
        if self.config.planning.use_distillation and episodes:
            episodes = await self.retriever.rank_results(
                query=problem,
                documents=episodes,
                algorithm="hybrid",
                auth_header=auth_header,
            )

        # Step 4: Generate plan using LLM
        plan_data = await self.generator.generate_plan(
            problem=problem,
            episodes=episodes,
            principles=principles
        )

        # Step 5: Ground plan (validation and adjustment)
        grounding_context = {}
        if self.config.planning.grounding_enabled:
            grounding_context = self.grounder.ground_plan(plan_data, problem)

        # Step 6: Create Plan object
        subtasks = [
            SubTask(**subtask) for subtask in plan_data.get("subtasks", [])
        ]

        plan = Plan(
            problem=problem,
            strategy=plan_data.get("strategy", "Execute step by step"),
            subtasks=subtasks,
            estimated_duration=plan_data.get("estimated_duration", 120.0),
            confidence=plan_data.get("confidence", 0.5),
            grounding_context=grounding_context,
            metadata={
                **(metadata or {}),
                "episodes_retrieved": len(episodes),
                "principles_retrieved": len(principles),
                "domain": domain,
                "category": category
            }
        )

        logger.info(
            "plan_created",
            subtasks_count=len(subtasks),
            confidence=plan.confidence,
            estimated_duration=plan.estimated_duration
        )

        return plan
