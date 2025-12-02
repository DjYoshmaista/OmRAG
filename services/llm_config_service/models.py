"""
Pydantic models for LLM Config Service.

✓ FUNCTIONAL - Complete data models for LLM configuration
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class LLMProvider(BaseModel):
    """Represents an LLM provider (e.g., OpenAI, Anthropic, local)."""

    provider_id: str = Field(..., description="Provider identifier (e.g., 'openai', 'anthropic')")
    name: str = Field(..., description="Human-readable provider name")
    description: str = Field(..., description="Provider description")
    requires_api_key: bool = Field(..., description="Whether provider requires API key")
    supported_features: List[str] = Field(
        default_factory=list,
        description="Features supported by provider (e.g., 'streaming', 'function_calling')"
    )
    status: str = Field(default="active", description="Provider status: active, deprecated, disabled")


class LLMModel(BaseModel):
    """Represents a specific LLM model."""

    model_config = {"protected_namespaces": ()}

    model_id: str = Field(..., description="Model identifier (e.g., 'gpt-4', 'claude-3-opus')")
    provider_id: str = Field(..., description="Parent provider identifier")
    name: str = Field(..., description="Human-readable model name")
    description: str = Field(..., description="Model description")
    context_window: int = Field(..., description="Maximum context window size (tokens)")
    max_output_tokens: int = Field(..., description="Maximum output tokens")
    supports_streaming: bool = Field(default=True, description="Whether model supports streaming")
    supports_function_calling: bool = Field(default=False, description="Whether model supports function calling")
    cost_per_1k_input_tokens: Optional[float] = Field(None, description="Cost per 1k input tokens (USD)")
    cost_per_1k_output_tokens: Optional[float] = Field(None, description="Cost per 1k output tokens (USD)")
    status: str = Field(default="active", description="Model status: active, beta, deprecated")


class LLMConfigParameters(BaseModel):
    """LLM generation parameters."""

    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    top_p: float = Field(default=1.0, ge=0.0, le=1.0, description="Nucleus sampling threshold")
    max_tokens: int = Field(default=2048, ge=1, le=100000, description="Maximum tokens to generate")
    frequency_penalty: float = Field(default=0.0, ge=-2.0, le=2.0, description="Frequency penalty")
    presence_penalty: float = Field(default=0.0, ge=-2.0, le=2.0, description="Presence penalty")
    stop_sequences: List[str] = Field(default_factory=list, description="Stop sequences")

    @field_validator('stop_sequences')
    @classmethod
    def validate_stop_sequences(cls, v):
        """Validate stop sequences."""
        if len(v) > 4:
            raise ValueError("Maximum 4 stop sequences allowed")
        return v


class LLMConfig(BaseModel):
    """Complete LLM configuration for a user."""

    model_config = {
        "protected_namespaces": (),
        "json_schema_extra": {
            "example": {
                "user_id": "user123",
                "provider_id": "openai",
                "model_id": "gpt-4",
                "api_key": "sk-...",
                "parameters": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "max_tokens": 2048
                }
            }
        }
    }

    config_id: Optional[str] = Field(None, description="Unique config ID")
    user_id: str = Field(..., description="User who owns this config")
    provider_id: str = Field(..., description="Selected provider")
    model_id: str = Field(..., description="Selected model")
    api_key: Optional[str] = Field(None, description="API key (stored encrypted)")
    parameters: LLMConfigParameters = Field(
        default_factory=LLMConfigParameters,
        description="Generation parameters"
    )
    custom_endpoint: Optional[str] = Field(None, description="Custom API endpoint (for local models)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    is_active: bool = Field(default=True, description="Whether config is active")


class LLMTestRequest(BaseModel):
    """Request to test an LLM configuration."""

    config: LLMConfig = Field(..., description="Configuration to test")
    prompt: str = Field(..., description="Test prompt", min_length=1, max_length=1000)

    model_config = {
        "json_schema_extra": {
            "example": {
                "config": {
                    "user_id": "user123",
                    "provider_id": "openai",
                    "model_id": "gpt-4",
                    "parameters": {"temperature": 0.7}
                },
                "prompt": "Hello, how are you?"
            }
        }
    }


class LLMTestResponse(BaseModel):
    """Response from testing an LLM configuration."""

    success: bool = Field(..., description="Whether test succeeded")
    response_text: Optional[str] = Field(None, description="LLM response (if successful)")
    error: Optional[str] = Field(None, description="Error message (if failed)")
    latency_ms: float = Field(..., description="Request latency in milliseconds")
    tokens_used: Optional[int] = Field(None, description="Total tokens used (input + output)")
    cost_usd: Optional[float] = Field(None, description="Estimated cost in USD")


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Service status: healthy, degraded, unhealthy")
    service: str = Field(default="llm-config-service", description="Service name")
    version: str = Field(default="1.0.0", description="Service version")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Check timestamp")
    dependencies: Dict[str, str] = Field(
        default_factory=dict,
        description="Dependency statuses (redis, etc.)"
    )
