import datetime

from google.protobuf import timestamp_pb2 as _timestamp_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class StepStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    STEP_STATUS_UNSPECIFIED: _ClassVar[StepStatus]
    STEP_STATUS_PENDING: _ClassVar[StepStatus]
    STEP_STATUS_RUNNING: _ClassVar[StepStatus]
    STEP_STATUS_SUCCESS: _ClassVar[StepStatus]
    STEP_STATUS_FAILED: _ClassVar[StepStatus]
    STEP_STATUS_SKIPPED: _ClassVar[StepStatus]
    STEP_STATUS_RETRY: _ClassVar[StepStatus]
STEP_STATUS_UNSPECIFIED: StepStatus
STEP_STATUS_PENDING: StepStatus
STEP_STATUS_RUNNING: StepStatus
STEP_STATUS_SUCCESS: StepStatus
STEP_STATUS_FAILED: StepStatus
STEP_STATUS_SKIPPED: StepStatus
STEP_STATUS_RETRY: StepStatus

class Episode(_message.Message):
    __slots__ = ("id", "created_at", "updated_at", "problem", "plan", "trajectory", "outcome", "metadata", "embedding")
    ID_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    PROBLEM_FIELD_NUMBER: _ClassVar[int]
    PLAN_FIELD_NUMBER: _ClassVar[int]
    TRAJECTORY_FIELD_NUMBER: _ClassVar[int]
    OUTCOME_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    EMBEDDING_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    problem: Problem
    plan: Plan
    trajectory: Trajectory
    outcome: Outcome
    metadata: EpisodeMetadata
    embedding: _containers.RepeatedScalarFieldContainer[float]
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., problem: _Optional[_Union[Problem, _Mapping]] = ..., plan: _Optional[_Union[Plan, _Mapping]] = ..., trajectory: _Optional[_Union[Trajectory, _Mapping]] = ..., outcome: _Optional[_Union[Outcome, _Mapping]] = ..., metadata: _Optional[_Union[EpisodeMetadata, _Mapping]] = ..., embedding: _Optional[_Iterable[float]] = ...) -> None: ...

class Problem(_message.Message):
    __slots__ = ("description", "category", "difficulty", "domain", "context")
    class ContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DIFFICULTY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    CONTEXT_FIELD_NUMBER: _ClassVar[int]
    description: str
    category: str
    difficulty: int
    domain: str
    context: _containers.ScalarMap[str, str]
    def __init__(self, description: _Optional[str] = ..., category: _Optional[str] = ..., difficulty: _Optional[int] = ..., domain: _Optional[str] = ..., context: _Optional[_Mapping[str, str]] = ...) -> None: ...

class Plan(_message.Message):
    __slots__ = ("plan_id", "strategy", "subtasks", "estimated_duration", "confidence")
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    SUBTASKS_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_DURATION_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    plan_id: str
    strategy: str
    subtasks: _containers.RepeatedCompositeFieldContainer[SubTask]
    estimated_duration: float
    confidence: float
    def __init__(self, plan_id: _Optional[str] = ..., strategy: _Optional[str] = ..., subtasks: _Optional[_Iterable[_Union[SubTask, _Mapping]]] = ..., estimated_duration: _Optional[float] = ..., confidence: _Optional[float] = ...) -> None: ...

class SubTask(_message.Message):
    __slots__ = ("id", "description", "tool", "parameters", "dependencies", "output_type")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TOOL_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_TYPE_FIELD_NUMBER: _ClassVar[int]
    id: str
    description: str
    tool: str
    parameters: _containers.ScalarMap[str, str]
    dependencies: _containers.RepeatedScalarFieldContainer[str]
    output_type: str
    def __init__(self, id: _Optional[str] = ..., description: _Optional[str] = ..., tool: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., dependencies: _Optional[_Iterable[str]] = ..., output_type: _Optional[str] = ...) -> None: ...

class Trajectory(_message.Message):
    __slots__ = ("steps", "total_duration", "tool_call_count", "retry_count")
    STEPS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_DURATION_FIELD_NUMBER: _ClassVar[int]
    TOOL_CALL_COUNT_FIELD_NUMBER: _ClassVar[int]
    RETRY_COUNT_FIELD_NUMBER: _ClassVar[int]
    steps: _containers.RepeatedCompositeFieldContainer[ExecutionStep]
    total_duration: float
    tool_call_count: int
    retry_count: int
    def __init__(self, steps: _Optional[_Iterable[_Union[ExecutionStep, _Mapping]]] = ..., total_duration: _Optional[float] = ..., tool_call_count: _Optional[int] = ..., retry_count: _Optional[int] = ...) -> None: ...

class ExecutionStep(_message.Message):
    __slots__ = ("step_number", "started_at", "completed_at", "subtask_id", "tool", "input", "output", "status", "error_message", "duration")
    STEP_NUMBER_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    TOOL_FIELD_NUMBER: _ClassVar[int]
    INPUT_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    step_number: int
    started_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    subtask_id: str
    tool: str
    input: str
    output: str
    status: StepStatus
    error_message: str
    duration: float
    def __init__(self, step_number: _Optional[int] = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., subtask_id: _Optional[str] = ..., tool: _Optional[str] = ..., input: _Optional[str] = ..., output: _Optional[str] = ..., status: _Optional[_Union[StepStatus, str]] = ..., error_message: _Optional[str] = ..., duration: _Optional[float] = ...) -> None: ...

class Outcome(_message.Message):
    __slots__ = ("success", "result", "reward", "quality_score", "user_satisfaction", "failure_reason", "metrics")
    class MetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    RESULT_FIELD_NUMBER: _ClassVar[int]
    REWARD_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    USER_SATISFACTION_FIELD_NUMBER: _ClassVar[int]
    FAILURE_REASON_FIELD_NUMBER: _ClassVar[int]
    METRICS_FIELD_NUMBER: _ClassVar[int]
    success: bool
    result: str
    reward: float
    quality_score: float
    user_satisfaction: float
    failure_reason: str
    metrics: _containers.ScalarMap[str, float]
    def __init__(self, success: bool = ..., result: _Optional[str] = ..., reward: _Optional[float] = ..., quality_score: _Optional[float] = ..., user_satisfaction: _Optional[float] = ..., failure_reason: _Optional[str] = ..., metrics: _Optional[_Mapping[str, float]] = ...) -> None: ...

class EpisodeMetadata(_message.Message):
    __slots__ = ("agent_version", "planner_model", "session_id", "user_id", "tags", "retrieval_count", "success_influence_count", "consolidated", "archived", "custom_fields")
    class CustomFieldsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    AGENT_VERSION_FIELD_NUMBER: _ClassVar[int]
    PLANNER_MODEL_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    RETRIEVAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_INFLUENCE_COUNT_FIELD_NUMBER: _ClassVar[int]
    CONSOLIDATED_FIELD_NUMBER: _ClassVar[int]
    ARCHIVED_FIELD_NUMBER: _ClassVar[int]
    CUSTOM_FIELDS_FIELD_NUMBER: _ClassVar[int]
    agent_version: str
    planner_model: str
    session_id: str
    user_id: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    retrieval_count: int
    success_influence_count: int
    consolidated: bool
    archived: bool
    custom_fields: _containers.ScalarMap[str, str]
    def __init__(self, agent_version: _Optional[str] = ..., planner_model: _Optional[str] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., retrieval_count: _Optional[int] = ..., success_influence_count: _Optional[int] = ..., consolidated: bool = ..., archived: bool = ..., custom_fields: _Optional[_Mapping[str, str]] = ...) -> None: ...

class StoreEpisodeRequest(_message.Message):
    __slots__ = ("episode", "auto_embed", "collection")
    EPISODE_FIELD_NUMBER: _ClassVar[int]
    AUTO_EMBED_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    episode: Episode
    auto_embed: bool
    collection: str
    def __init__(self, episode: _Optional[_Union[Episode, _Mapping]] = ..., auto_embed: bool = ..., collection: _Optional[str] = ...) -> None: ...

class StoreEpisodeResponse(_message.Message):
    __slots__ = ("episode_id", "success", "error_message", "embedding")
    EPISODE_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    EMBEDDING_FIELD_NUMBER: _ClassVar[int]
    episode_id: str
    success: bool
    error_message: str
    embedding: _containers.RepeatedScalarFieldContainer[float]
    def __init__(self, episode_id: _Optional[str] = ..., success: bool = ..., error_message: _Optional[str] = ..., embedding: _Optional[_Iterable[float]] = ...) -> None: ...

class GetEpisodeRequest(_message.Message):
    __slots__ = ("episode_id", "include_trajectory", "collection")
    EPISODE_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TRAJECTORY_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    episode_id: str
    include_trajectory: bool
    collection: str
    def __init__(self, episode_id: _Optional[str] = ..., include_trajectory: bool = ..., collection: _Optional[str] = ...) -> None: ...

class GetEpisodeResponse(_message.Message):
    __slots__ = ("episode", "found", "error_message")
    EPISODE_FIELD_NUMBER: _ClassVar[int]
    FOUND_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    episode: Episode
    found: bool
    error_message: str
    def __init__(self, episode: _Optional[_Union[Episode, _Mapping]] = ..., found: bool = ..., error_message: _Optional[str] = ...) -> None: ...

class QueryEmbedding(_message.Message):
    __slots__ = ("values",)
    VALUES_FIELD_NUMBER: _ClassVar[int]
    values: _containers.RepeatedScalarFieldContainer[float]
    def __init__(self, values: _Optional[_Iterable[float]] = ...) -> None: ...

class SearchEpisodesRequest(_message.Message):
    __slots__ = ("embedding_query", "text_query", "top_k", "min_similarity", "filter", "collection")
    EMBEDDING_QUERY_FIELD_NUMBER: _ClassVar[int]
    TEXT_QUERY_FIELD_NUMBER: _ClassVar[int]
    TOP_K_FIELD_NUMBER: _ClassVar[int]
    MIN_SIMILARITY_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    embedding_query: QueryEmbedding
    text_query: str
    top_k: int
    min_similarity: float
    filter: EpisodeFilter
    collection: str
    def __init__(self, embedding_query: _Optional[_Union[QueryEmbedding, _Mapping]] = ..., text_query: _Optional[str] = ..., top_k: _Optional[int] = ..., min_similarity: _Optional[float] = ..., filter: _Optional[_Union[EpisodeFilter, _Mapping]] = ..., collection: _Optional[str] = ...) -> None: ...

class EpisodeFilter(_message.Message):
    __slots__ = ("success_only", "has_success_filter", "categories", "domains", "tags", "min_reward", "has_min_reward", "min_quality", "has_min_quality", "created_after", "created_before", "session_id", "exclude_archived")
    SUCCESS_ONLY_FIELD_NUMBER: _ClassVar[int]
    HAS_SUCCESS_FILTER_FIELD_NUMBER: _ClassVar[int]
    CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    DOMAINS_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    MIN_REWARD_FIELD_NUMBER: _ClassVar[int]
    HAS_MIN_REWARD_FIELD_NUMBER: _ClassVar[int]
    MIN_QUALITY_FIELD_NUMBER: _ClassVar[int]
    HAS_MIN_QUALITY_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    EXCLUDE_ARCHIVED_FIELD_NUMBER: _ClassVar[int]
    success_only: bool
    has_success_filter: bool
    categories: _containers.RepeatedScalarFieldContainer[str]
    domains: _containers.RepeatedScalarFieldContainer[str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    min_reward: float
    has_min_reward: bool
    min_quality: float
    has_min_quality: bool
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    session_id: str
    exclude_archived: bool
    def __init__(self, success_only: bool = ..., has_success_filter: bool = ..., categories: _Optional[_Iterable[str]] = ..., domains: _Optional[_Iterable[str]] = ..., tags: _Optional[_Iterable[str]] = ..., min_reward: _Optional[float] = ..., has_min_reward: bool = ..., min_quality: _Optional[float] = ..., has_min_quality: bool = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., session_id: _Optional[str] = ..., exclude_archived: bool = ...) -> None: ...

class SearchEpisodesResponse(_message.Message):
    __slots__ = ("results", "total_matches", "search_duration_ms", "error_message")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_MATCHES_FIELD_NUMBER: _ClassVar[int]
    SEARCH_DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[EpisodeSearchResult]
    total_matches: int
    search_duration_ms: float
    error_message: str
    def __init__(self, results: _Optional[_Iterable[_Union[EpisodeSearchResult, _Mapping]]] = ..., total_matches: _Optional[int] = ..., search_duration_ms: _Optional[float] = ..., error_message: _Optional[str] = ...) -> None: ...

class EpisodeSearchResult(_message.Message):
    __slots__ = ("episode", "similarity", "rank")
    EPISODE_FIELD_NUMBER: _ClassVar[int]
    SIMILARITY_FIELD_NUMBER: _ClassVar[int]
    RANK_FIELD_NUMBER: _ClassVar[int]
    episode: Episode
    similarity: float
    rank: int
    def __init__(self, episode: _Optional[_Union[Episode, _Mapping]] = ..., similarity: _Optional[float] = ..., rank: _Optional[int] = ...) -> None: ...

class BatchStoreEpisodesRequest(_message.Message):
    __slots__ = ("episodes", "auto_embed", "collection")
    EPISODES_FIELD_NUMBER: _ClassVar[int]
    AUTO_EMBED_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    episodes: _containers.RepeatedCompositeFieldContainer[Episode]
    auto_embed: bool
    collection: str
    def __init__(self, episodes: _Optional[_Iterable[_Union[Episode, _Mapping]]] = ..., auto_embed: bool = ..., collection: _Optional[str] = ...) -> None: ...

class BatchStoreEpisodesResponse(_message.Message):
    __slots__ = ("episode_ids", "success_count", "failure_count", "error_messages")
    EPISODE_IDS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    FAILURE_COUNT_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGES_FIELD_NUMBER: _ClassVar[int]
    episode_ids: _containers.RepeatedScalarFieldContainer[str]
    success_count: int
    failure_count: int
    error_messages: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, episode_ids: _Optional[_Iterable[str]] = ..., success_count: _Optional[int] = ..., failure_count: _Optional[int] = ..., error_messages: _Optional[_Iterable[str]] = ...) -> None: ...

class UpdateEpisodeMetadataRequest(_message.Message):
    __slots__ = ("episode_id", "metadata", "update_mask", "collection")
    EPISODE_ID_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    UPDATE_MASK_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    episode_id: str
    metadata: EpisodeMetadata
    update_mask: _containers.RepeatedScalarFieldContainer[str]
    collection: str
    def __init__(self, episode_id: _Optional[str] = ..., metadata: _Optional[_Union[EpisodeMetadata, _Mapping]] = ..., update_mask: _Optional[_Iterable[str]] = ..., collection: _Optional[str] = ...) -> None: ...

class UpdateEpisodeMetadataResponse(_message.Message):
    __slots__ = ("success", "error_message")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    success: bool
    error_message: str
    def __init__(self, success: bool = ..., error_message: _Optional[str] = ...) -> None: ...

class DeleteEpisodeRequest(_message.Message):
    __slots__ = ("episode_id", "collection", "soft_delete")
    EPISODE_ID_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    SOFT_DELETE_FIELD_NUMBER: _ClassVar[int]
    episode_id: str
    collection: str
    soft_delete: bool
    def __init__(self, episode_id: _Optional[str] = ..., collection: _Optional[str] = ..., soft_delete: bool = ...) -> None: ...

class DeleteEpisodeResponse(_message.Message):
    __slots__ = ("success", "error_message")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    success: bool
    error_message: str
    def __init__(self, success: bool = ..., error_message: _Optional[str] = ...) -> None: ...

class EpisodeStatistics(_message.Message):
    __slots__ = ("total_episodes", "successful_episodes", "failed_episodes", "average_reward", "average_quality", "average_duration", "episodes_by_category", "episodes_by_domain")
    class EpisodesByCategoryEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class EpisodesByDomainEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    TOTAL_EPISODES_FIELD_NUMBER: _ClassVar[int]
    SUCCESSFUL_EPISODES_FIELD_NUMBER: _ClassVar[int]
    FAILED_EPISODES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_REWARD_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_QUALITY_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_DURATION_FIELD_NUMBER: _ClassVar[int]
    EPISODES_BY_CATEGORY_FIELD_NUMBER: _ClassVar[int]
    EPISODES_BY_DOMAIN_FIELD_NUMBER: _ClassVar[int]
    total_episodes: int
    successful_episodes: int
    failed_episodes: int
    average_reward: float
    average_quality: float
    average_duration: float
    episodes_by_category: _containers.ScalarMap[str, int]
    episodes_by_domain: _containers.ScalarMap[str, int]
    def __init__(self, total_episodes: _Optional[int] = ..., successful_episodes: _Optional[int] = ..., failed_episodes: _Optional[int] = ..., average_reward: _Optional[float] = ..., average_quality: _Optional[float] = ..., average_duration: _Optional[float] = ..., episodes_by_category: _Optional[_Mapping[str, int]] = ..., episodes_by_domain: _Optional[_Mapping[str, int]] = ...) -> None: ...

class GetStatisticsRequest(_message.Message):
    __slots__ = ("collection", "filter")
    COLLECTION_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    collection: str
    filter: EpisodeFilter
    def __init__(self, collection: _Optional[str] = ..., filter: _Optional[_Union[EpisodeFilter, _Mapping]] = ...) -> None: ...

class GetStatisticsResponse(_message.Message):
    __slots__ = ("statistics", "error_message")
    STATISTICS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    statistics: EpisodeStatistics
    error_message: str
    def __init__(self, statistics: _Optional[_Union[EpisodeStatistics, _Mapping]] = ..., error_message: _Optional[str] = ...) -> None: ...
