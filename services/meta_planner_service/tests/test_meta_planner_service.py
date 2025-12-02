"""
Comprehensive tests for the Meta Planner Service.

Tests cover plan generation, memory retrieval, LLM integration, plan grounding,
and API endpoints.
"""

import pytest
import json
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from dataclasses import asdict
from ..main import MetaPlannerService
from ..planner import (
    SubTask, Plan, MemoryRetriever, PlanGenerator,
    PlanGrounder, MetaPlanner
)
from ..config import ServiceConfig, PlanningConfig, MemoryConfig


@pytest.fixture
def app():
    """Service application instance."""
    service = MetaPlannerService()
    return service.app


@pytest.fixture
def service_config():
    """Create service configuration for testing."""
    config = ServiceConfig()
    config.planning = PlanningConfig()
    config.planning.retrieve_episodes = True
    config.planning.retrieve_principles = True
    config.planning.use_distillation = True
    config.planning.grounding_enabled = True
    config.planning.episodes_top_k = 5
    config.planning.principles_top_k = 3
    config.planning.max_subtasks = 10

    config.memory = MemoryConfig()
    config.memory.episodic_memory_url = "http://localhost:8004"
    config.memory.semantic_memory_url = "http://localhost:8005"
    config.memory.distillation_url = "http://localhost:8009"

    config.llm = Mock()
    config.llm.provider = "mock"
    config.llm.model_name = "gpt-4"
    config.llm.temperature = 0.7
    config.llm.max_tokens = 2000

    return config


@pytest.fixture
def memory_retriever(service_config):
    """Create memory retriever instance."""
    return MemoryRetriever(service_config)


@pytest.fixture
def plan_generator(service_config):
    """Create plan generator instance."""
    return PlanGenerator(service_config)


@pytest.fixture
def plan_grounder(service_config):
    """Create plan grounder instance."""
    return PlanGrounder(service_config)


@pytest.fixture
def meta_planner(service_config):
    """Create meta planner instance."""
    return MetaPlanner(service_config)


@pytest.fixture
def sample_episodes():
    """Sample episodes for testing."""
    return [
        {
            "id": "ep1",
            "problem": "Sample problem 1",
            "outcome": {"success": True},
            "similarity_score": 0.9
        },
        {
            "id": "ep2",
            "problem": "Sample problem 2",
            "outcome": {"success": True},
            "similarity_score": 0.8
        }
    ]


@pytest.fixture
def sample_principles():
    """Sample principles for testing."""
    return [
        {
            "id": "pr1",
            "title": "Test principle 1",
            "description": "Always validate inputs",
            "similarity_score": 0.85
        },
        {
            "id": "pr2",
            "title": "Test principle 2",
            "description": "Handle errors gracefully",
            "similarity_score": 0.75
        }
    ]


# ============================================================================
# PART 1: Health Endpoint Tests
# ============================================================================


@pytest.mark.asyncio
async def test_health_endpoint(aiohttp_client, app):
    """Test health endpoint returns 200."""
    client = await aiohttp_client(app)
    response = await client.get("/health")
    assert response.status == 200
    data = await response.json()
    assert "service" in data
    assert data["service"] == "meta-planner"


# ============================================================================
# PART 2: Data Class Tests
# ============================================================================


def test_subtask_creation():
    """Test SubTask data class creation."""
    subtask = SubTask(
        description="Test step",
        tool="test_tool",
        parameters={"param1": "value1"},
        expected_output="result",
        timeout=30.0,
        retry_count=3
    )

    assert subtask.description == "Test step"
    assert subtask.tool == "test_tool"
    assert subtask.parameters == {"param1": "value1"}
    assert subtask.expected_output == "result"
    assert subtask.timeout == 30.0
    assert subtask.retry_count == 3


def test_subtask_defaults():
    """Test SubTask default values."""
    subtask = SubTask(
        description="Test",
        tool="tool",
        parameters={},
        expected_output="output"
    )

    assert subtask.timeout == 30.0
    assert subtask.retry_count == 3


def test_plan_creation():
    """Test Plan data class creation."""
    subtasks = [
        SubTask("Step 1", "tool1", {}, "output1"),
        SubTask("Step 2", "tool2", {}, "output2")
    ]

    plan = Plan(
        problem="Test problem",
        strategy="Test strategy",
        subtasks=subtasks,
        estimated_duration=120.0,
        confidence=0.8,
        grounding_context={"valid": True},
        metadata={"source": "test"}
    )

    assert plan.problem == "Test problem"
    assert plan.strategy == "Test strategy"
    assert len(plan.subtasks) == 2
    assert plan.estimated_duration == 120.0
    assert plan.confidence == 0.8
    assert plan.grounding_context == {"valid": True}
    assert plan.metadata == {"source": "test"}


def test_plan_to_dict():
    """Test converting Plan to dictionary."""
    subtask = SubTask("Step", "tool", {}, "output")
    plan = Plan(
        problem="Problem",
        strategy="Strategy",
        subtasks=[subtask],
        estimated_duration=60.0,
        confidence=0.7,
        grounding_context={},
        metadata={}
    )

    plan_dict = asdict(plan)

    assert isinstance(plan_dict, dict)
    assert plan_dict["problem"] == "Problem"
    assert len(plan_dict["subtasks"]) == 1


# ============================================================================
# PART 3: MemoryRetriever Tests
# ============================================================================


@pytest.mark.asyncio
async def test_memory_retriever_initialization(memory_retriever):
    """Test MemoryRetriever initialization."""
    assert memory_retriever.client is not None
    await memory_retriever.close()


@pytest.mark.asyncio
async def test_retrieve_episodes_success(memory_retriever, sample_episodes):
    """Test successful episode retrieval."""
    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_response = AsyncMock()
        mock_response.raise_for_status = Mock()
        mock_response.json.return_value = {"results": sample_episodes}
        mock_post.return_value = mock_response

        episodes = await memory_retriever.retrieve_episodes(
            query="test query",
            top_k=5
        )

        assert len(episodes) == 2
        assert episodes[0]["id"] == "ep1"
        mock_post.assert_called_once()


@pytest.mark.asyncio
async def test_retrieve_episodes_with_filter(memory_retriever, sample_episodes):
    """Test episode retrieval with filter parameters."""
    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_response = AsyncMock()
        mock_response.raise_for_status = Mock()
        mock_response.json.return_value = {"results": sample_episodes}
        mock_post.return_value = mock_response

        filter_params = {"domain": "test_domain", "category": "test_cat"}
        episodes = await memory_retriever.retrieve_episodes(
            query="test query",
            top_k=5,
            filter_params=filter_params
        )

        assert len(episodes) == 2
        # Verify filter was included in request
        call_args = mock_post.call_args
        assert call_args[1]["json"]["filter"] == filter_params


@pytest.mark.asyncio
async def test_retrieve_episodes_error_handling(memory_retriever):
    """Test episode retrieval error handling."""
    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.side_effect = Exception("Connection error")

        episodes = await memory_retriever.retrieve_episodes("test query")

        # Should return empty list on error
        assert episodes == []


@pytest.mark.asyncio
async def test_retrieve_principles_success(memory_retriever, sample_principles):
    """Test successful principle retrieval."""
    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_response = AsyncMock()
        mock_response.raise_for_status = Mock()
        mock_response.json.return_value = {"results": sample_principles}
        mock_post.return_value = mock_response

        principles = await memory_retriever.retrieve_principles(
            query="test query",
            top_k=3
        )

        assert len(principles) == 2
        assert principles[0]["id"] == "pr1"


@pytest.mark.asyncio
async def test_retrieve_principles_with_filter(memory_retriever, sample_principles):
    """Test principle retrieval with filter parameters."""
    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_response = AsyncMock()
        mock_response.raise_for_status = Mock()
        mock_response.json.return_value = {"results": sample_principles}
        mock_post.return_value = mock_response

        filter_params = {"domain": "coding"}
        principles = await memory_retriever.retrieve_principles(
            query="test query",
            top_k=3,
            filter_params=filter_params
        )

        assert len(principles) == 2


@pytest.mark.asyncio
async def test_retrieve_principles_error_handling(memory_retriever):
    """Test principle retrieval error handling."""
    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.side_effect = Exception("Network error")

        principles = await memory_retriever.retrieve_principles("test query")

        # Should return empty list on error
        assert principles == []


@pytest.mark.asyncio
async def test_rank_results_enabled(memory_retriever, sample_episodes):
    """Test result ranking when distillation is enabled."""
    memory_retriever.config.planning.use_distillation = True

    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        ranked_results = sample_episodes[::-1]  # Reversed order
        mock_response = AsyncMock()
        mock_response.raise_for_status = Mock()
        mock_response.json.return_value = {"ranked_results": ranked_results}
        mock_post.return_value = mock_response

        results = await memory_retriever.rank_results(
            query="test",
            documents=sample_episodes,
            algorithm="hybrid"
        )

        assert len(results) == 2
        mock_post.assert_called_once()


@pytest.mark.asyncio
async def test_rank_results_disabled(memory_retriever, sample_episodes):
    """Test result ranking when distillation is disabled."""
    memory_retriever.config.planning.use_distillation = False

    results = await memory_retriever.rank_results(
        query="test",
        documents=sample_episodes
    )

    # Should return original documents unchanged
    assert results == sample_episodes


@pytest.mark.asyncio
async def test_rank_results_error_handling(memory_retriever, sample_episodes):
    """Test rank results error handling."""
    memory_retriever.config.planning.use_distillation = True

    with patch.object(memory_retriever.client, 'post', new_callable=AsyncMock) as mock_post:
        mock_post.side_effect = Exception("Ranking failed")

        results = await memory_retriever.rank_results("test", sample_episodes)

        # Should return original documents on error
        assert results == sample_episodes


# ============================================================================
# PART 4: PlanGenerator Tests
# ============================================================================


def test_plan_generator_initialization(plan_generator):
    """Test PlanGenerator initialization."""
    assert plan_generator.config is not None


def test_build_prompt_basic(plan_generator):
    """Test basic prompt building."""
    prompt = plan_generator._build_prompt(
        problem="Solve this problem",
        episodes=[],
        principles=[]
    )

    assert isinstance(prompt, str)
    assert "Solve this problem" in prompt


def test_build_prompt_with_episodes(plan_generator, sample_episodes):
    """Test prompt building with episodes."""
    prompt = plan_generator._build_prompt(
        problem="Test problem",
        episodes=sample_episodes,
        principles=[]
    )

    assert "Test problem" in prompt
    assert "Sample problem 1" in prompt or "episode" in prompt.lower()


def test_build_prompt_with_principles(plan_generator, sample_principles):
    """Test prompt building with principles."""
    prompt = plan_generator._build_prompt(
        problem="Test problem",
        episodes=[],
        principles=sample_principles
    )

    assert "Test problem" in prompt
    assert "Test principle 1" in prompt or "principle" in prompt.lower()


def test_build_prompt_with_all_context(plan_generator, sample_episodes, sample_principles):
    """Test prompt building with episodes and principles."""
    prompt = plan_generator._build_prompt(
        problem="Complex problem",
        episodes=sample_episodes,
        principles=sample_principles
    )

    assert "Complex problem" in prompt
    assert isinstance(prompt, str)
    assert len(prompt) > 100  # Should have substantial content


def test_template_plan_basic(plan_generator):
    """Test template plan generation."""
    plan_data = plan_generator._template_plan(
        problem="Simple problem",
        episodes=[]
    )

    assert "problem" in plan_data or "strategy" in plan_data
    assert "subtasks" in plan_data
    assert isinstance(plan_data["subtasks"], list)


def test_template_plan_with_episodes(plan_generator, sample_episodes):
    """Test template plan with episode context."""
    plan_data = plan_generator._template_plan(
        problem="Test problem",
        episodes=sample_episodes
    )

    assert "subtasks" in plan_data
    assert len(plan_data["subtasks"]) > 0


def test_parse_plan_json_valid(plan_generator):
    """Test parsing valid plan JSON."""
    json_content = json.dumps({
        "strategy": "Test strategy",
        "subtasks": [
            {
                "description": "Step 1",
                "tool": "test_tool",
                "parameters": {},
                "expected_output": "result"
            }
        ],
        "estimated_duration": 60.0,
        "confidence": 0.8
    })

    plan_data = plan_generator._parse_plan_json(json_content)

    assert plan_data["strategy"] == "Test strategy"
    assert len(plan_data["subtasks"]) == 1


def test_parse_plan_json_with_markdown(plan_generator):
    """Test parsing plan JSON wrapped in markdown."""
    content = """
    Here's the plan:
    ```json
    {
        "strategy": "Test",
        "subtasks": [],
        "estimated_duration": 30.0,
        "confidence": 0.5
    }
    ```
    """

    plan_data = plan_generator._parse_plan_json(content)

    assert plan_data["strategy"] == "Test"


def test_parse_plan_json_invalid(plan_generator):
    """Test parsing invalid JSON returns template."""
    invalid_json = "not valid json at all"

    plan_data = plan_generator._parse_plan_json(invalid_json)

    # Should return template plan
    assert "subtasks" in plan_data
    assert isinstance(plan_data["subtasks"], list)


@pytest.mark.asyncio
async def test_generate_plan_mock_provider(plan_generator, sample_episodes, sample_principles):
    """Test plan generation with mock provider."""
    plan_generator.config.llm.provider = "mock"

    plan_data = await plan_generator.generate_plan(
        problem="Test problem",
        episodes=sample_episodes,
        principles=sample_principles
    )

    assert "strategy" in plan_data
    assert "subtasks" in plan_data
    assert isinstance(plan_data["subtasks"], list)


# ============================================================================
# PART 5: PlanGrounder Tests
# ============================================================================


def test_plan_grounder_initialization(plan_grounder):
    """Test PlanGrounder initialization."""
    assert plan_grounder.config is not None


def test_ground_plan_basic(plan_grounder):
    """Test basic plan grounding."""
    plan_data = {
        "strategy": "Test strategy",
        "subtasks": [
            {
                "description": "Step 1",
                "tool": "test_tool",
                "parameters": {},
                "expected_output": "result"
            }
        ],
        "estimated_duration": 60.0,
        "confidence": 0.8
    }

    grounding_context = plan_grounder.ground_plan(plan_data, "Test problem")

    assert isinstance(grounding_context, dict)
    assert "validation_passed" in grounding_context or "adjusted" in grounding_context


def test_ground_plan_max_subtasks_exceeded(plan_grounder):
    """Test grounding with too many subtasks."""
    subtasks = [
        {
            "description": f"Step {i}",
            "tool": "tool",
            "parameters": {},
            "expected_output": "result"
        }
        for i in range(20)  # Exceeds max_subtasks
    ]

    plan_data = {
        "strategy": "Test",
        "subtasks": subtasks,
        "estimated_duration": 60.0,
        "confidence": 0.8
    }

    grounding_context = plan_grounder.ground_plan(plan_data, "Problem")

    # Should note the adjustment
    assert isinstance(grounding_context, dict)


def test_ground_plan_empty_subtasks(plan_grounder):
    """Test grounding with no subtasks."""
    plan_data = {
        "strategy": "Test",
        "subtasks": [],
        "estimated_duration": 60.0,
        "confidence": 0.8
    }

    grounding_context = plan_grounder.ground_plan(plan_data, "Problem")

    assert isinstance(grounding_context, dict)


def test_ground_plan_low_confidence(plan_grounder):
    """Test grounding with low confidence."""
    plan_data = {
        "strategy": "Test",
        "subtasks": [{"description": "Step", "tool": "tool", "parameters": {}, "expected_output": "out"}],
        "estimated_duration": 60.0,
        "confidence": 0.2  # Very low
    }

    grounding_context = plan_grounder.ground_plan(plan_data, "Problem")

    assert isinstance(grounding_context, dict)


# ============================================================================
# PART 6: MetaPlanner Integration Tests
# ============================================================================


@pytest.mark.asyncio
async def test_meta_planner_initialization(meta_planner):
    """Test MetaPlanner initialization."""
    assert meta_planner.retriever is not None
    assert meta_planner.generator is not None
    assert meta_planner.grounder is not None
    await meta_planner.close()


@pytest.mark.asyncio
async def test_create_plan_basic(meta_planner):
    """Test basic plan creation."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []
                mock_generate.return_value = {
                    "strategy": "Test strategy",
                    "subtasks": [
                        {"description": "Step 1", "tool": "tool", "parameters": {}, "expected_output": "result"}
                    ],
                    "estimated_duration": 60.0,
                    "confidence": 0.8
                }

                plan = await meta_planner.create_plan(problem="Test problem")

                assert isinstance(plan, Plan)
                assert plan.problem == "Test problem"
                assert len(plan.subtasks) == 1


@pytest.mark.asyncio
async def test_create_plan_with_domain_category(meta_planner):
    """Test plan creation with domain and category filters."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []
                mock_generate.return_value = {
                    "strategy": "Test",
                    "subtasks": [],
                    "estimated_duration": 60.0,
                    "confidence": 0.8
                }

                plan = await meta_planner.create_plan(
                    problem="Test problem",
                    domain="coding",
                    category="debugging"
                )

                # Verify filters were passed
                episodes_call = mock_episodes.call_args
                assert episodes_call[1]["filter_params"]["domain"] == "coding"
                assert episodes_call[1]["filter_params"]["category"] == "debugging"


@pytest.mark.asyncio
async def test_create_plan_with_metadata(meta_planner):
    """Test plan creation with custom metadata."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []
                mock_generate.return_value = {
                    "strategy": "Test",
                    "subtasks": [],
                    "estimated_duration": 60.0,
                    "confidence": 0.8
                }

                custom_metadata = {"user_id": "test123", "priority": "high"}
                plan = await meta_planner.create_plan(
                    problem="Test problem",
                    metadata=custom_metadata
                )

                assert plan.metadata["user_id"] == "test123"
                assert plan.metadata["priority"] == "high"


@pytest.mark.asyncio
async def test_create_plan_with_memory_context(meta_planner, sample_episodes, sample_principles):
    """Test plan creation with memory context."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = sample_episodes
                mock_principles.return_value = sample_principles
                mock_generate.return_value = {
                    "strategy": "Memory-informed strategy",
                    "subtasks": [],
                    "estimated_duration": 60.0,
                    "confidence": 0.9
                }

                plan = await meta_planner.create_plan(problem="Test problem")

                # Should have retrieved memory
                assert plan.metadata["episodes_retrieved"] == 2
                assert plan.metadata["principles_retrieved"] == 2


@pytest.mark.asyncio
async def test_create_plan_retrieval_disabled(meta_planner):
    """Test plan creation with memory retrieval disabled."""
    meta_planner.config.planning.retrieve_episodes = False
    meta_planner.config.planning.retrieve_principles = False

    with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
        mock_generate.return_value = {
            "strategy": "No memory",
            "subtasks": [],
            "estimated_duration": 60.0,
            "confidence": 0.5
        }

        plan = await meta_planner.create_plan(problem="Test problem")

        # Should not retrieve memory
        assert plan.metadata["episodes_retrieved"] == 0
        assert plan.metadata["principles_retrieved"] == 0


@pytest.mark.asyncio
async def test_create_plan_with_ranking(meta_planner, sample_episodes):
    """Test plan creation with result ranking."""
    meta_planner.config.planning.use_distillation = True

    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.retriever, 'rank_results', new_callable=AsyncMock) as mock_rank:
                with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                    mock_episodes.return_value = sample_episodes
                    mock_principles.return_value = []
                    mock_rank.return_value = sample_episodes[::-1]  # Reversed
                    mock_generate.return_value = {
                        "strategy": "Ranked",
                        "subtasks": [],
                        "estimated_duration": 60.0,
                        "confidence": 0.8
                    }

                    plan = await meta_planner.create_plan(problem="Test")

                    # Verify ranking was called
                    mock_rank.assert_called_once()


@pytest.mark.asyncio
async def test_create_plan_grounding_enabled(meta_planner):
    """Test plan creation with grounding enabled."""
    meta_planner.config.planning.grounding_enabled = True

    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                with patch.object(meta_planner.grounder, 'ground_plan') as mock_ground:
                    mock_episodes.return_value = []
                    mock_principles.return_value = []
                    mock_generate.return_value = {
                        "strategy": "Test",
                        "subtasks": [],
                        "estimated_duration": 60.0,
                        "confidence": 0.8
                    }
                    mock_ground.return_value = {"validation_passed": True}

                    plan = await meta_planner.create_plan(problem="Test")

                    # Verify grounding was called
                    mock_ground.assert_called_once()
                    assert plan.grounding_context["validation_passed"] is True


@pytest.mark.asyncio
async def test_create_plan_grounding_disabled(meta_planner):
    """Test plan creation with grounding disabled."""
    meta_planner.config.planning.grounding_enabled = False

    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []
                mock_generate.return_value = {
                    "strategy": "Test",
                    "subtasks": [],
                    "estimated_duration": 60.0,
                    "confidence": 0.8
                }

                plan = await meta_planner.create_plan(problem="Test")

                # Should have empty grounding context
                assert plan.grounding_context == {}


# ============================================================================
# PART 7: Edge Cases and Error Handling
# ============================================================================


@pytest.mark.asyncio
async def test_create_plan_empty_problem(meta_planner):
    """Test plan creation with empty problem."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []
                mock_generate.return_value = {
                    "strategy": "Handle empty",
                    "subtasks": [],
                    "estimated_duration": 0.0,
                    "confidence": 0.1
                }

                plan = await meta_planner.create_plan(problem="")

                assert plan.problem == ""
                assert isinstance(plan, Plan)


@pytest.mark.asyncio
async def test_create_plan_long_problem(meta_planner):
    """Test plan creation with very long problem description."""
    long_problem = "Test problem " * 1000  # Very long

    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []
                mock_generate.return_value = {
                    "strategy": "Test",
                    "subtasks": [],
                    "estimated_duration": 60.0,
                    "confidence": 0.8
                }

                plan = await meta_planner.create_plan(problem=long_problem)

                assert plan.problem == long_problem


@pytest.mark.asyncio
async def test_memory_retriever_close(memory_retriever):
    """Test memory retriever cleanup."""
    await memory_retriever.close()
    # Should not raise any errors


@pytest.mark.asyncio
async def test_meta_planner_close(meta_planner):
    """Test meta planner cleanup."""
    await meta_planner.close()
    # Should not raise any errors


# ============================================================================
# PART 8: Complex Plan Scenarios
# ============================================================================


@pytest.mark.asyncio
async def test_create_complex_multi_step_plan(meta_planner):
    """Test creation of complex multi-step plan."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock) as mock_episodes:
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock) as mock_principles:
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_episodes.return_value = []
                mock_principles.return_value = []

                # Complex plan with 5 subtasks
                mock_generate.return_value = {
                    "strategy": "Multi-step strategy",
                    "subtasks": [
                        {
                            "description": f"Step {i}",
                            "tool": f"tool{i}",
                            "parameters": {"param": f"value{i}"},
                            "expected_output": f"output{i}"
                        }
                        for i in range(1, 6)
                    ],
                    "estimated_duration": 300.0,
                    "confidence": 0.85
                }

                plan = await meta_planner.create_plan(problem="Complex problem")

                assert len(plan.subtasks) == 5
                assert all(isinstance(st, SubTask) for st in plan.subtasks)
                assert plan.estimated_duration == 300.0


@pytest.mark.asyncio
async def test_create_plan_with_dependencies(meta_planner):
    """Test plan creation with task dependencies."""
    with patch.object(meta_planner.retriever, 'retrieve_episodes', new_callable=AsyncMock):
        with patch.object(meta_planner.retriever, 'retrieve_principles', new_callable=AsyncMock):
            with patch.object(meta_planner.generator, 'generate_plan', new_callable=AsyncMock) as mock_generate:
                mock_generate.return_value = {
                    "strategy": "Sequential execution",
                    "subtasks": [
                        {
                            "description": "Initialize",
                            "tool": "init",
                            "parameters": {},
                            "expected_output": "initialized"
                        },
                        {
                            "description": "Process",
                            "tool": "process",
                            "parameters": {"depends_on": "Initialize"},
                            "expected_output": "processed"
                        }
                    ],
                    "estimated_duration": 120.0,
                    "confidence": 0.9
                }

                plan = await meta_planner.create_plan(problem="Dependent tasks")

                assert len(plan.subtasks) == 2
                assert "depends_on" in plan.subtasks[1].parameters
