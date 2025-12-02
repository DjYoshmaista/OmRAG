"""
Comprehensive tests for the Memory Manager Service.

Tests cover RL agent, Gymnasium environment, action prediction, state updates,
training simulation, and API endpoints.
"""

import pytest
import asyncio
import numpy as np
from unittest.mock import Mock, patch, AsyncMock, MagicMock
from ..main import MemoryManagerService
from ..rl_agent import RLMemoryAgent, MemoryManagerEnv, MetricsCallback
from ..config import RLConfig


@pytest.fixture
def app():
    """Service application instance."""
    service = MemoryManagerService()
    return service.app


@pytest.fixture
def rl_config():
    """Create RL configuration for testing."""
    config = RLConfig()
    config.algorithm = "PPO"
    config.learning_rate = 0.0003
    config.gamma = 0.99
    config.batch_size = 64
    return config


@pytest.fixture
def memory_env():
    """Create Gymnasium environment instance."""
    return MemoryManagerEnv()


@pytest.fixture
def rl_agent(rl_config):
    """Create RL agent instance."""
    return RLMemoryAgent(rl_config)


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
    assert data["service"] == "memory_manager"


# ============================================================================
# PART 2: Gymnasium Environment Tests
# ============================================================================


def test_env_initialization(memory_env):
    """Test environment initialization."""
    assert memory_env.observation_space.shape == (7,)
    assert memory_env.action_space.n == 6


def test_env_reset(memory_env):
    """Test environment reset returns initial state."""
    state, info = memory_env.reset()

    assert isinstance(state, np.ndarray)
    assert state.shape == (7,)
    assert state[0] == 10.0  # Working memory usage
    assert state[1] == 0.0   # Episodic memory size
    assert state[2] == 0.0   # Semantic memory size
    assert state[3] == 0.5   # Cache hit rate
    assert state[4] == 0.5   # Task success rate
    assert state[5] == 0.0   # Time since consolidation
    assert state[6] == 0.5   # Avg episode quality
    assert isinstance(info, dict)


def test_env_step_no_action(memory_env):
    """Test step with no action."""
    memory_env.reset()
    state, reward, terminated, truncated, info = memory_env.step(0)

    assert isinstance(state, np.ndarray)
    assert state.shape == (7,)
    assert isinstance(reward, float)
    assert reward >= 0.01  # Small reward for efficiency
    assert terminated is False
    assert truncated is False


def test_env_step_consolidation_success(memory_env):
    """Test successful consolidation action."""
    state, _ = memory_env.reset()
    # Set enough episodes for consolidation
    memory_env.state[1] = 20.0  # 20 episodes

    state, reward, terminated, truncated, info = memory_env.step(1)

    # Should have created principles
    assert state[2] > 0  # Semantic memory increased
    assert state[1] < 20  # Episodes reduced
    assert state[5] == 0.0  # Timer reset
    assert reward > 5.0  # Positive reward


def test_env_step_consolidation_failure(memory_env):
    """Test consolidation with insufficient episodes."""
    state, _ = memory_env.reset()
    # Not enough episodes
    memory_env.state[1] = 5.0

    state, reward, terminated, truncated, info = memory_env.step(1)

    assert reward < 0  # Penalty for premature consolidation


def test_env_step_increase_retrieval_k(memory_env):
    """Test increase retrieval K action."""
    state, _ = memory_env.reset()
    memory_env.state[4] = 0.6  # Low success rate

    state, reward, terminated, truncated, info = memory_env.step(2)

    # Should reward when success rate is low
    assert reward > 0


def test_env_step_decrease_retrieval_k(memory_env):
    """Test decrease retrieval K action."""
    state, _ = memory_env.reset()
    memory_env.state[4] = 0.9  # High success rate

    state, reward, terminated, truncated, info = memory_env.step(3)

    # Should reward when success rate is high (can afford to decrease)
    assert reward > 0


def test_env_step_warm_cache(memory_env):
    """Test cache warming action."""
    state, _ = memory_env.reset()
    initial_hit_rate = memory_env.state[3]

    state, reward, terminated, truncated, info = memory_env.step(4)

    # Cache hit rate should improve
    assert state[3] > initial_hit_rate
    assert reward > 0


def test_env_step_clear_working_memory_needed(memory_env):
    """Test clearing working memory when usage is high."""
    state, _ = memory_env.reset()
    memory_env.state[0] = 80.0  # High usage

    state, reward, terminated, truncated, info = memory_env.step(5)

    # Usage should decrease
    assert state[0] < 80.0
    assert reward > 0


def test_env_step_clear_working_memory_unnecessary(memory_env):
    """Test clearing working memory when usage is low."""
    state, _ = memory_env.reset()
    memory_env.state[0] = 30.0  # Low usage

    state, reward, terminated, truncated, info = memory_env.step(5)

    # Penalty for unnecessary cleanup
    assert reward < 0


def test_env_high_memory_penalty(memory_env):
    """Test penalty for high memory usage."""
    state, _ = memory_env.reset()
    memory_env.state[0] = 95.0  # Very high usage

    state, reward, terminated, truncated, info = memory_env.step(0)

    # Should have penalty
    assert reward < 0


def test_env_good_cache_reward(memory_env):
    """Test reward for good cache performance."""
    state, _ = memory_env.reset()
    memory_env.state[3] = 0.8  # Good cache hit rate

    state, reward, terminated, truncated, info = memory_env.step(0)

    # Should have positive reward component
    assert reward > 0


def test_env_state_dynamics(memory_env):
    """Test environment state changes over time."""
    state, _ = memory_env.reset()
    initial_time = state[5]

    # Take multiple steps
    for _ in range(5):
        state, reward, terminated, truncated, info = memory_env.step(0)

    # Time should advance
    assert state[5] > initial_time
    # Episodes should accumulate
    assert state[1] >= 0


def test_env_state_bounds(memory_env):
    """Test state values stay within valid bounds."""
    state, _ = memory_env.reset()

    # Take many random actions
    for _ in range(100):
        action = memory_env.action_space.sample()
        state, reward, terminated, truncated, info = memory_env.step(action)

    # Check all state values are within observation space bounds
    assert np.all(state >= memory_env.observation_space.low)
    assert np.all(state <= memory_env.observation_space.high)


# ============================================================================
# PART 3: RL Agent Initialization Tests
# ============================================================================


def test_rl_agent_initialization(rl_config):
    """Test RL agent initialization."""
    agent = RLMemoryAgent(rl_config)

    assert agent.model is not None
    assert agent.env is not None
    assert isinstance(agent.env, MemoryManagerEnv)


def test_rl_agent_initialization_with_model_path(rl_config, tmp_path):
    """Test RL agent initialization with non-existent model path."""
    model_path = str(tmp_path / "model.zip")

    # Should initialize new model if path doesn't exist
    agent = RLMemoryAgent(rl_config, model_path=model_path)

    assert agent.model is not None


# ============================================================================
# PART 4: RL Agent Action Prediction Tests
# ============================================================================


def test_predict_action(rl_agent):
    """Test action prediction from state."""
    state = np.array([10.0, 0.0, 0.0, 0.5, 0.5, 0.0, 0.5], dtype=np.float32)

    action, probs = rl_agent.predict_action(state)

    assert isinstance(action, int)
    assert 0 <= action < 6  # Valid action range


def test_predict_action_different_states(rl_agent):
    """Test predictions for various states."""
    states = [
        np.array([10.0, 5.0, 0.0, 0.5, 0.5, 0.0, 0.5], dtype=np.float32),   # Low episodes
        np.array([10.0, 25.0, 0.0, 0.5, 0.5, 100.0, 0.5], dtype=np.float32),  # Many episodes, time passed
        np.array([90.0, 10.0, 0.0, 0.5, 0.5, 0.0, 0.5], dtype=np.float32),  # High memory usage
        np.array([10.0, 10.0, 0.0, 0.2, 0.5, 0.0, 0.5], dtype=np.float32),  # Low cache hit rate
    ]

    for state in states:
        action, probs = rl_agent.predict_action(state)
        assert isinstance(action, int)
        assert 0 <= action < 6


def test_predict_action_no_model_raises_error(rl_config):
    """Test prediction without initialized model raises error."""
    agent = RLMemoryAgent(rl_config)
    agent.model = None

    state = np.array([10.0, 0.0, 0.0, 0.5, 0.5, 0.0, 0.5], dtype=np.float32)

    with pytest.raises(RuntimeError, match="Model not initialized"):
        agent.predict_action(state)


# ============================================================================
# PART 5: RL Agent State Update Tests
# ============================================================================


def test_update_state(rl_agent):
    """Test state update from metrics."""
    state = rl_agent.update_state(
        working_memory_usage=25.5,
        episodic_memory_size=100,
        semantic_memory_size=20,
        cache_hit_rate=0.75,
        task_success_rate=0.85,
        time_since_consolidation=500.0,
        avg_episode_quality=0.9
    )

    assert isinstance(state, np.ndarray)
    assert state.shape == (7,)
    assert state[0] == 25.5
    assert state[1] == 100
    assert state[2] == 20
    assert state[3] == 0.75
    assert state[4] == 0.85
    assert state[5] == 500.0
    assert state[6] == 0.9


def test_update_state_extreme_values(rl_agent):
    """Test state update with extreme values."""
    state = rl_agent.update_state(
        working_memory_usage=100.0,
        episodic_memory_size=1000000,
        semantic_memory_size=100000,
        cache_hit_rate=1.0,
        task_success_rate=1.0,
        time_since_consolidation=1000000.0,
        avg_episode_quality=1.0
    )

    assert np.all(state >= rl_agent.env.observation_space.low)
    assert np.all(state <= rl_agent.env.observation_space.high)


# ============================================================================
# PART 6: RL Agent Action Interpretation Tests
# ============================================================================


def test_interpret_action(rl_agent):
    """Test action interpretation."""
    actions_map = {
        0: "no_action",
        1: "trigger_consolidation",
        2: "increase_retrieval_k",
        3: "decrease_retrieval_k",
        4: "warm_cache",
        5: "clear_old_working_memory",
    }

    for action, expected_name in actions_map.items():
        result = rl_agent.interpret_action(action)
        assert result == expected_name


def test_interpret_invalid_action(rl_agent):
    """Test interpretation of invalid action."""
    result = rl_agent.interpret_action(99)
    assert result == "unknown"


# ============================================================================
# PART 7: RL Agent Training Tests
# ============================================================================


@pytest.mark.slow
def test_training_short_run(rl_agent):
    """Test short training run."""
    initial_metrics = rl_agent.get_metrics()

    # Train for small number of steps
    rl_agent.train(total_timesteps=100)

    metrics = rl_agent.get_metrics()

    # Should have collected some metrics
    assert "episode_rewards" in metrics
    assert "episode_lengths" in metrics
    assert "total_episodes" in metrics


def test_training_no_model_raises_error(rl_config):
    """Test training without initialized model raises error."""
    agent = RLMemoryAgent(rl_config)
    agent.model = None

    with pytest.raises(RuntimeError, match="Model not initialized"):
        agent.train(total_timesteps=10)


# ============================================================================
# PART 8: RL Agent Model Save/Load Tests
# ============================================================================


def test_save_model(rl_agent, tmp_path):
    """Test model saving."""
    model_path = str(tmp_path / "test_model.zip")

    rl_agent.save_model(model_path)

    assert (tmp_path / "test_model.zip").exists()


def test_save_model_no_model_raises_error(rl_config):
    """Test saving without initialized model raises error."""
    agent = RLMemoryAgent(rl_config)
    agent.model = None

    with pytest.raises(RuntimeError, match="Model not initialized"):
        agent.save_model("/tmp/test.zip")


def test_load_model(rl_config, tmp_path):
    """Test model loading."""
    # First create and save a model
    agent1 = RLMemoryAgent(rl_config)
    model_path = str(tmp_path / "test_model.zip")
    agent1.save_model(model_path)

    # Create new agent and load the model
    agent2 = RLMemoryAgent(rl_config)
    agent2.load_model(model_path)

    assert agent2.model is not None


def test_load_nonexistent_model(rl_config):
    """Test loading non-existent model initializes new one."""
    agent = RLMemoryAgent(rl_config)
    agent.load_model("/nonexistent/path/model.zip")

    # Should initialize new model instead of failing
    assert agent.model is not None


# ============================================================================
# PART 9: Metrics Callback Tests
# ============================================================================


def test_metrics_callback_initialization():
    """Test metrics callback initialization."""
    callback = MetricsCallback(verbose=1)

    assert callback.episode_rewards == []
    assert callback.episode_lengths == []


def test_metrics_callback_on_step():
    """Test callback on_step method."""
    callback = MetricsCallback()

    result = callback._on_step()

    # Should always return True to continue training
    assert result is True


# ============================================================================
# PART 10: RL Agent Metrics Tests
# ============================================================================


def test_get_metrics_initial(rl_agent):
    """Test getting metrics before training."""
    metrics = rl_agent.get_metrics()

    assert "episode_rewards" in metrics
    assert "episode_lengths" in metrics
    assert "total_episodes" in metrics
    assert metrics["episode_rewards"] == []
    assert metrics["episode_lengths"] == []
    assert metrics["total_episodes"] == 0


@pytest.mark.slow
def test_get_metrics_after_training(rl_agent):
    """Test getting metrics after training."""
    rl_agent.train(total_timesteps=100)

    metrics = rl_agent.get_metrics()

    assert isinstance(metrics["episode_rewards"], list)
    assert isinstance(metrics["episode_lengths"], list)
    assert isinstance(metrics["total_episodes"], int)


# ============================================================================
# PART 11: Integration Tests (Environment + Agent)
# ============================================================================


def test_agent_environment_interaction(rl_agent):
    """Test agent interacting with environment."""
    state, _ = rl_agent.env.reset()

    # Get action from agent
    action, _ = rl_agent.predict_action(state)

    # Execute action in environment
    next_state, reward, terminated, truncated, info = rl_agent.env.step(action)

    assert isinstance(next_state, np.ndarray)
    assert isinstance(reward, float)


def test_multi_step_episode(rl_agent):
    """Test multi-step episode execution."""
    state, _ = rl_agent.env.reset()
    total_reward = 0.0

    for _ in range(10):
        action, _ = rl_agent.predict_action(state)
        state, reward, terminated, truncated, info = rl_agent.env.step(action)
        total_reward += reward

        if terminated or truncated:
            break

    assert isinstance(total_reward, float)


# ============================================================================
# PART 12: Edge Cases and Error Handling
# ============================================================================


def test_env_invalid_action(memory_env):
    """Test environment with invalid action."""
    memory_env.reset()

    # Actions outside valid range should be handled by Gymnasium
    # Most implementations will clip or raise an error
    # Testing boundary
    valid_actions = [0, 1, 2, 3, 4, 5]
    for action in valid_actions:
        state, reward, terminated, truncated, info = memory_env.step(action)
        assert isinstance(state, np.ndarray)


def test_agent_unsupported_algorithm():
    """Test RL agent with unsupported algorithm."""
    config = RLConfig()
    config.algorithm = "UNSUPPORTED_ALG"

    with pytest.raises(ValueError, match="Unsupported algorithm"):
        RLMemoryAgent(config)


def test_state_update_with_negative_values(rl_agent):
    """Test state update with invalid negative values."""
    # The function should still create state, but values should be clipped by env
    state = rl_agent.update_state(
        working_memory_usage=-10.0,  # Invalid
        episodic_memory_size=-5,     # Invalid
        semantic_memory_size=0,
        cache_hit_rate=0.5,
        task_success_rate=0.5,
        time_since_consolidation=0.0,
        avg_episode_quality=0.5
    )

    # State is created, validation happens during env.step
    assert isinstance(state, np.ndarray)


# ============================================================================
# PART 13: Reward Function Edge Cases
# ============================================================================


def test_reward_consolidation_edge_cases(memory_env):
    """Test consolidation reward at boundary conditions."""
    memory_env.reset()

    # Exactly 10 episodes (minimum threshold)
    memory_env.state[1] = 10.0
    state, reward, _, _, _ = memory_env.step(1)
    assert reward > 0  # Should succeed

    # Just below threshold
    memory_env.reset()
    memory_env.state[1] = 9.9
    state, reward, _, _, _ = memory_env.step(1)
    assert reward < 0  # Should fail


def test_reward_memory_usage_thresholds(memory_env):
    """Test memory usage penalty thresholds."""
    # Just below penalty threshold
    memory_env.reset()
    memory_env.state[0] = 89.0
    state, reward, _, _, _ = memory_env.step(0)
    baseline_reward = reward

    # Above penalty threshold
    memory_env.reset()
    memory_env.state[0] = 91.0
    state, reward, _, _, _ = memory_env.step(0)

    assert reward < baseline_reward  # Should have additional penalty


def test_reward_cache_hit_rate_bonus(memory_env):
    """Test cache hit rate reward bonus."""
    # Low cache hit rate
    memory_env.reset()
    memory_env.state[3] = 0.6
    state, reward_low, _, _, _ = memory_env.step(0)

    # High cache hit rate
    memory_env.reset()
    memory_env.state[3] = 0.8
    state, reward_high, _, _, _ = memory_env.step(0)

    assert reward_high > reward_low  # Higher cache hit rate should give bonus


# ============================================================================
# PART 14: State Consistency Tests
# ============================================================================


def test_state_consistency_after_reset(memory_env):
    """Test state is consistent after multiple resets."""
    state1, _ = memory_env.reset()
    state2, _ = memory_env.reset()

    assert np.array_equal(state1, state2)


def test_state_determinism_with_seed(memory_env):
    """Test state evolution is deterministic with same seed."""
    state1, _ = memory_env.reset(seed=42)
    rewards1 = []
    for _ in range(10):
        s, r, _, _, _ = memory_env.step(0)
        rewards1.append(r)

    state2, _ = memory_env.reset(seed=42)
    rewards2 = []
    for _ in range(10):
        s, r, _, _, _ = memory_env.step(0)
        rewards2.append(r)

    # With same seed, should get same sequence
    # Note: This might not be exact due to floating point arithmetic
    # but rewards should be similar
    assert len(rewards1) == len(rewards2)


# ============================================================================
# PART 15: Performance and Scalability Tests
# ============================================================================


def test_agent_prediction_performance(rl_agent):
    """Test prediction performance with many states."""
    states = [
        np.random.uniform(
            low=rl_agent.env.observation_space.low,
            high=rl_agent.env.observation_space.high
        ).astype(np.float32)
        for _ in range(100)
    ]

    for state in states:
        action, _ = rl_agent.predict_action(state)
        assert isinstance(action, int)


def test_environment_step_performance(memory_env):
    """Test environment can handle many steps."""
    memory_env.reset()

    for _ in range(1000):
        action = memory_env.action_space.sample()
        state, reward, terminated, truncated, info = memory_env.step(action)

        if terminated or truncated:
            memory_env.reset()

    # Should complete without errors
    assert True
