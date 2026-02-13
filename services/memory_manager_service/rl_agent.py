"""
Reinforcement Learning Agent for Memory Management.

The RL agent learns to make optimal decisions about:
- When to consolidate episodes into principles
- Which episodes to retrieve for context
- Memory allocation and eviction policies
- Cache warming strategies
"""

import logging
from typing import Dict, Any, Optional, Tuple
import numpy as np
import gymnasium as gym
from gymnasium import spaces

import torch
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback

from .config import RLConfig
from shared.utils.python.accelerator import resolve_device


logger = logging.getLogger(__name__)


class MemoryManagerEnv(gym.Env):
    """
    Gymnasium environment for memory management decisions.

    State Space:
    - Working memory usage (%)
    - Episodic memory size
    - Semantic memory size
    - Recent cache hit rate
    - Recent task success rate
    - Time since last consolidation
    - Average episode quality

    Action Space:
    - 0: No action (wait)
    - 1: Trigger consolidation
    - 2: Increase retrieval K
    - 3: Decrease retrieval K
    - 4: Warm cache (prefetch)
    - 5: Clear old working memory
    """

    def __init__(self):
        super().__init__()

        # State: 7 continuous values
        self.observation_space = spaces.Box(
            low=np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
            high=np.array([100.0, 1e6, 1e5, 1.0, 1.0, 1e6, 1.0]),
            dtype=np.float32,
        )

        # Action: 6 discrete actions
        self.action_space = spaces.Discrete(6)

        # Internal state
        self.reset()

    def reset(self, seed: Optional[int] = None, options: Optional[Dict] = None) -> Tuple[np.ndarray, Dict]:
        """Reset environment to initial state."""
        super().reset(seed=seed)

        self.state = np.array([
            10.0,  # Working memory usage (%)
            0.0,   # Episodic memory size
            0.0,   # Semantic memory size
            0.5,   # Cache hit rate
            0.5,   # Task success rate
            0.0,   # Time since last consolidation
            0.5,   # Average episode quality
        ], dtype=np.float32)

        return self.state, {}

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """
        Execute action and return new state, reward, termination, truncation, info.

        Reward function:
        - Positive reward for successful consolidations
        - Positive reward for high cache hit rates
        - Positive reward for task success
        - Negative reward for excessive memory usage
        - Negative reward for unnecessary actions
        """
        reward = 0.0

        # Action effects
        if action == 0:  # No action
            reward += 0.01  # Small reward for efficiency

        elif action == 1:  # Trigger consolidation
            if self.state[1] >= 10:  # Enough episodes
                # Successful consolidation
                new_principles = min(5, self.state[1] // 10)
                self.state[2] += new_principles  # Increase semantic memory
                self.state[1] *= 0.9  # Reduce some episodes (archived)
                self.state[5] = 0.0  # Reset consolidation timer
                reward += 5.0 + new_principles * 0.5
            else:
                reward -= 1.0  # Penalty for premature consolidation

        elif action == 2:  # Increase retrieval K
            # May improve context but increases latency
            reward += 0.5 if self.state[4] < 0.7 else -0.5

        elif action == 3:  # Decrease retrieval K
            # Faster but may reduce context quality
            reward += 0.5 if self.state[4] > 0.8 else -0.5

        elif action == 4:  # Warm cache
            # Improve cache hit rate
            self.state[3] = min(1.0, self.state[3] + 0.1)
            reward += 1.0

        elif action == 5:  # Clear old working memory
            if self.state[0] > 70:  # High usage
                self.state[0] *= 0.7  # Reduce usage
                reward += 2.0
            else:
                reward -= 0.5  # Unnecessary cleanup

        # Simulate environment dynamics
        self.state[0] = np.clip(self.state[0] + np.random.uniform(-5, 10), 0, 100)  # Working memory grows
        self.state[1] += np.random.poisson(0.5)  # Episodes accumulate
        self.state[5] += 1.0  # Time passes

        # Reward components
        if self.state[0] > 90:
            reward -= 2.0  # Penalty for high memory usage

        if self.state[3] > 0.7:
            reward += 0.5  # Reward for good cache performance

        # Episode ends after 100 steps (or could be continuous)
        terminated = False
        truncated = False

        return self.state, reward, terminated, truncated, {}

    def render(self):
        """Render current state (optional)."""
        pass


class MetricsCallback(BaseCallback):
    """Callback for tracking training metrics."""

    def __init__(self, verbose: int = 0):
        super().__init__(verbose)
        self.episode_rewards = []
        self.episode_lengths = []

    def _on_step(self) -> bool:
        return True

    def _on_rollout_end(self) -> None:
        """Called at the end of a rollout."""
        if len(self.model.ep_info_buffer) > 0:
            self.episode_rewards.append(np.mean([ep_info["r"] for ep_info in self.model.ep_info_buffer]))
            self.episode_lengths.append(np.mean([ep_info["l"] for ep_info in self.model.ep_info_buffer]))


class RLMemoryAgent:
    """
    Reinforcement Learning agent for memory management decisions.

    Uses PPO (Proximal Policy Optimization) to learn optimal memory management policies.
    """

    def __init__(self, config: RLConfig, model_path: Optional[str] = None):
        self.config = config
        self.model_path = model_path
        self.env = MemoryManagerEnv()
        self.model: Optional[PPO] = None
        self.metrics_callback = MetricsCallback()

        # Initialize or load model
        if model_path:
            self.load_model(model_path)
        else:
            self._init_model()

    def _init_model(self) -> None:
        """Initialize RL model."""
        logger.info(f"Initializing {self.config.algorithm} agent")

        if self.config.algorithm == "PPO":
            device = resolve_device(self.config.device, logger=logger)
            self.model = PPO(
                "MlpPolicy",
                self.env,
                learning_rate=self.config.learning_rate,
                gamma=self.config.gamma,
                batch_size=self.config.batch_size,
                device=device,
                verbose=1,
            )
        else:
            raise ValueError(f"Unsupported algorithm: {self.config.algorithm}")

        logger.info("RL agent initialized")

    def predict_action(self, state: np.ndarray) -> Tuple[int, Optional[np.ndarray]]:
        """
        Predict best action given current state.

        Args:
            state: Current environment state

        Returns:
            Tuple of (action, action_probabilities)
        """
        if self.model is None:
            raise RuntimeError("Model not initialized")

        action, _states = self.model.predict(state, deterministic=False)
        return int(action), None

    def train(self, total_timesteps: int = 10000) -> None:
        """
        Train the RL agent.

        Args:
            total_timesteps: Number of timesteps to train for
        """
        if self.model is None:
            raise RuntimeError("Model not initialized")

        logger.info(f"Training agent for {total_timesteps} timesteps")

        self.model.learn(
            total_timesteps=total_timesteps,
            callback=self.metrics_callback,
        )

        logger.info("Training completed")

    def save_model(self, path: Optional[str] = None) -> None:
        """Save model to disk."""
        if self.model is None:
            raise RuntimeError("Model not initialized")

        save_path = path or self.model_path
        if save_path:
            self.model.save(save_path)
            logger.info(f"Model saved to {save_path}")

    def load_model(self, path: str) -> None:
        """Load model from disk."""
        try:
            self.model = PPO.load(path, env=self.env)
            logger.info(f"Model loaded from {path}")
        except FileNotFoundError:
            logger.warning(f"Model file not found: {path}, initializing new model")
            self._init_model()

    def get_metrics(self) -> Dict[str, Any]:
        """Get training metrics."""
        return {
            "episode_rewards": self.metrics_callback.episode_rewards[-10:] if self.metrics_callback.episode_rewards else [],
            "episode_lengths": self.metrics_callback.episode_lengths[-10:] if self.metrics_callback.episode_lengths else [],
            "total_episodes": len(self.metrics_callback.episode_rewards),
        }

    def update_state(
        self,
        working_memory_usage: float,
        episodic_memory_size: int,
        semantic_memory_size: int,
        cache_hit_rate: float,
        task_success_rate: float,
        time_since_consolidation: float,
        avg_episode_quality: float,
    ) -> np.ndarray:
        """
        Update environment state from real metrics.

        Returns:
            Current state vector
        """
        state = np.array([
            working_memory_usage,
            episodic_memory_size,
            semantic_memory_size,
            cache_hit_rate,
            task_success_rate,
            time_since_consolidation,
            avg_episode_quality,
        ], dtype=np.float32)

        return state

    def interpret_action(self, action: int) -> str:
        """Convert action number to human-readable description."""
        actions = {
            0: "no_action",
            1: "trigger_consolidation",
            2: "increase_retrieval_k",
            3: "decrease_retrieval_k",
            4: "warm_cache",
            5: "clear_old_working_memory",
        }
        return actions.get(action, "unknown")
