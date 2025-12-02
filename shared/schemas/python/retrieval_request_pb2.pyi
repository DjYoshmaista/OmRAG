import datetime

from google.protobuf import timestamp_pb2 as _timestamp_pb2
import omrag_common_pb2 as _omrag_common_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class RetrievalType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RETRIEVAL_TYPE_UNSPECIFIED: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_EPISODIC_SIMILARITY: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_EPISODIC_SEQUENTIAL: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_SEMANTIC_PRINCIPLES: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_SEMANTIC_RELATIONSHIPS: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_WORKING_STATE: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_HYBRID: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_ASSOCIATIVE: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_TEMPORAL: _ClassVar[RetrievalType]
    RETRIEVAL_TYPE_EXACT_MATCH: _ClassVar[RetrievalType]

class RetrievalMode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RETRIEVAL_MODE_UNSPECIFIED: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_SIMILARITY: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_SEMANTIC: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_KEYWORD: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_HYBRID: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_EXACT: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_FUZZY: _ClassVar[RetrievalMode]
    RETRIEVAL_MODE_CONCEPTUAL: _ClassVar[RetrievalMode]

class RankingStrategy(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    RANKING_STRATEGY_UNSPECIFIED: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_SIMILARITY: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_RECENCY: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_FREQUENCY: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_QUALITY: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_REWARD: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_HYBRID: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_LEARNED: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_CONTEXTUAL: _ClassVar[RankingStrategy]
    RANKING_STRATEGY_DIVERSIFIED: _ClassVar[RankingStrategy]
RETRIEVAL_TYPE_UNSPECIFIED: RetrievalType
RETRIEVAL_TYPE_EPISODIC_SIMILARITY: RetrievalType
RETRIEVAL_TYPE_EPISODIC_SEQUENTIAL: RetrievalType
RETRIEVAL_TYPE_SEMANTIC_PRINCIPLES: RetrievalType
RETRIEVAL_TYPE_SEMANTIC_RELATIONSHIPS: RetrievalType
RETRIEVAL_TYPE_WORKING_STATE: RetrievalType
RETRIEVAL_TYPE_HYBRID: RetrievalType
RETRIEVAL_TYPE_ASSOCIATIVE: RetrievalType
RETRIEVAL_TYPE_TEMPORAL: RetrievalType
RETRIEVAL_TYPE_EXACT_MATCH: RetrievalType
RETRIEVAL_MODE_UNSPECIFIED: RetrievalMode
RETRIEVAL_MODE_SIMILARITY: RetrievalMode
RETRIEVAL_MODE_SEMANTIC: RetrievalMode
RETRIEVAL_MODE_KEYWORD: RetrievalMode
RETRIEVAL_MODE_HYBRID: RetrievalMode
RETRIEVAL_MODE_EXACT: RetrievalMode
RETRIEVAL_MODE_FUZZY: RetrievalMode
RETRIEVAL_MODE_CONCEPTUAL: RetrievalMode
RANKING_STRATEGY_UNSPECIFIED: RankingStrategy
RANKING_STRATEGY_SIMILARITY: RankingStrategy
RANKING_STRATEGY_RECENCY: RankingStrategy
RANKING_STRATEGY_FREQUENCY: RankingStrategy
RANKING_STRATEGY_QUALITY: RankingStrategy
RANKING_STRATEGY_REWARD: RankingStrategy
RANKING_STRATEGY_HYBRID: RankingStrategy
RANKING_STRATEGY_LEARNED: RankingStrategy
RANKING_STRATEGY_CONTEXTUAL: RankingStrategy
RANKING_STRATEGY_DIVERSIFIED: RankingStrategy

class RetrievalRequest(_message.Message):
    __slots__ = ("id", "created_at", "executed_at", "type", "mode", "source_service", "session_id", "user_id", "text_query", "structured_query", "limit", "similarity_threshold", "include_metadata", "include_content", "filter", "ranking_strategy", "ranking_features", "explain_ranking", "context", "preferred_sources", "exclude_sources", "use_cache", "timeout_seconds", "async_execution", "metadata", "tags", "priority")
    class ContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    EXECUTED_AT_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    MODE_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    TEXT_QUERY_FIELD_NUMBER: _ClassVar[int]
    STRUCTURED_QUERY_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    SIMILARITY_THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_METADATA_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_CONTENT_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    RANKING_STRATEGY_FIELD_NUMBER: _ClassVar[int]
    RANKING_FEATURES_FIELD_NUMBER: _ClassVar[int]
    EXPLAIN_RANKING_FIELD_NUMBER: _ClassVar[int]
    CONTEXT_FIELD_NUMBER: _ClassVar[int]
    PREFERRED_SOURCES_FIELD_NUMBER: _ClassVar[int]
    EXCLUDE_SOURCES_FIELD_NUMBER: _ClassVar[int]
    USE_CACHE_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    ASYNC_EXECUTION_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    executed_at: _timestamp_pb2.Timestamp
    type: RetrievalType
    mode: RetrievalMode
    source_service: str
    session_id: str
    user_id: str
    text_query: str
    structured_query: str
    limit: int
    similarity_threshold: float
    include_metadata: bool
    include_content: bool
    filter: RetrievalFilter
    ranking_strategy: RankingStrategy
    ranking_features: _containers.RepeatedScalarFieldContainer[str]
    explain_ranking: bool
    context: _containers.ScalarMap[str, str]
    preferred_sources: _containers.RepeatedScalarFieldContainer[str]
    exclude_sources: _containers.RepeatedScalarFieldContainer[str]
    use_cache: bool
    timeout_seconds: int
    async_execution: bool
    metadata: _containers.ScalarMap[str, str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    priority: int
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., executed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., type: _Optional[_Union[RetrievalType, str]] = ..., mode: _Optional[_Union[RetrievalMode, str]] = ..., source_service: _Optional[str] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., text_query: _Optional[str] = ..., structured_query: _Optional[str] = ..., limit: _Optional[int] = ..., similarity_threshold: _Optional[float] = ..., include_metadata: bool = ..., include_content: bool = ..., filter: _Optional[_Union[RetrievalFilter, _Mapping]] = ..., ranking_strategy: _Optional[_Union[RankingStrategy, str]] = ..., ranking_features: _Optional[_Iterable[str]] = ..., explain_ranking: bool = ..., context: _Optional[_Mapping[str, str]] = ..., preferred_sources: _Optional[_Iterable[str]] = ..., exclude_sources: _Optional[_Iterable[str]] = ..., use_cache: bool = ..., timeout_seconds: _Optional[int] = ..., async_execution: bool = ..., metadata: _Optional[_Mapping[str, str]] = ..., tags: _Optional[_Iterable[str]] = ..., priority: _Optional[int] = ...) -> None: ...

class RetrievalFilter(_message.Message):
    __slots__ = ("include_episodic", "include_semantic", "include_working", "success_only", "categories", "domains", "min_reward", "min_quality", "tags", "active_principles_only", "principle_categories", "min_confidence", "min_quality_score", "min_episode_count", "created_after", "created_before", "updated_after", "min_retrieval_count", "min_success_rate", "text_contains", "text_not_contains", "required_tags", "excluded_tags", "custom_filters")
    class CustomFiltersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    INCLUDE_EPISODIC_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SEMANTIC_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_WORKING_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_ONLY_FIELD_NUMBER: _ClassVar[int]
    CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    DOMAINS_FIELD_NUMBER: _ClassVar[int]
    MIN_REWARD_FIELD_NUMBER: _ClassVar[int]
    MIN_QUALITY_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_PRINCIPLES_ONLY_FIELD_NUMBER: _ClassVar[int]
    PRINCIPLE_CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    MIN_CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    MIN_QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    MIN_EPISODE_COUNT_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    MIN_RETRIEVAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    MIN_SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    TEXT_CONTAINS_FIELD_NUMBER: _ClassVar[int]
    TEXT_NOT_CONTAINS_FIELD_NUMBER: _ClassVar[int]
    REQUIRED_TAGS_FIELD_NUMBER: _ClassVar[int]
    EXCLUDED_TAGS_FIELD_NUMBER: _ClassVar[int]
    CUSTOM_FILTERS_FIELD_NUMBER: _ClassVar[int]
    include_episodic: bool
    include_semantic: bool
    include_working: bool
    success_only: bool
    categories: _containers.RepeatedScalarFieldContainer[str]
    domains: _containers.RepeatedScalarFieldContainer[str]
    min_reward: float
    min_quality: float
    tags: _containers.RepeatedScalarFieldContainer[str]
    active_principles_only: bool
    principle_categories: _containers.RepeatedScalarFieldContainer[str]
    min_confidence: float
    min_quality_score: float
    min_episode_count: int
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    updated_after: _timestamp_pb2.Timestamp
    min_retrieval_count: int
    min_success_rate: float
    text_contains: str
    text_not_contains: str
    required_tags: _containers.RepeatedScalarFieldContainer[str]
    excluded_tags: _containers.RepeatedScalarFieldContainer[str]
    custom_filters: _containers.ScalarMap[str, str]
    def __init__(self, include_episodic: bool = ..., include_semantic: bool = ..., include_working: bool = ..., success_only: bool = ..., categories: _Optional[_Iterable[str]] = ..., domains: _Optional[_Iterable[str]] = ..., min_reward: _Optional[float] = ..., min_quality: _Optional[float] = ..., tags: _Optional[_Iterable[str]] = ..., active_principles_only: bool = ..., principle_categories: _Optional[_Iterable[str]] = ..., min_confidence: _Optional[float] = ..., min_quality_score: _Optional[float] = ..., min_episode_count: _Optional[int] = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., min_retrieval_count: _Optional[int] = ..., min_success_rate: _Optional[float] = ..., text_contains: _Optional[str] = ..., text_not_contains: _Optional[str] = ..., required_tags: _Optional[_Iterable[str]] = ..., excluded_tags: _Optional[_Iterable[str]] = ..., custom_filters: _Optional[_Mapping[str, str]] = ...) -> None: ...

class RetrievalResult(_message.Message):
    __slots__ = ("id", "type", "relevance_score", "similarity_score", "confidence_score", "title", "description", "content", "category", "domain", "created_at", "updated_at", "metadata", "tags", "retrieval_count", "success_rate", "application_count", "ranking_score", "ranking_explanation", "feature_scores", "related_ids", "parent_ids", "child_ids", "source_memory", "collection_name", "partition_name")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class FeatureScoresEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    RELEVANCE_SCORE_FIELD_NUMBER: _ClassVar[int]
    SIMILARITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_SCORE_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CONTENT_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    RETRIEVAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_COUNT_FIELD_NUMBER: _ClassVar[int]
    RANKING_SCORE_FIELD_NUMBER: _ClassVar[int]
    RANKING_EXPLANATION_FIELD_NUMBER: _ClassVar[int]
    FEATURE_SCORES_FIELD_NUMBER: _ClassVar[int]
    RELATED_IDS_FIELD_NUMBER: _ClassVar[int]
    PARENT_IDS_FIELD_NUMBER: _ClassVar[int]
    CHILD_IDS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_MEMORY_FIELD_NUMBER: _ClassVar[int]
    COLLECTION_NAME_FIELD_NUMBER: _ClassVar[int]
    PARTITION_NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    type: RetrievalType
    relevance_score: float
    similarity_score: float
    confidence_score: float
    title: str
    description: str
    content: str
    category: str
    domain: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    metadata: _containers.ScalarMap[str, str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    retrieval_count: int
    success_rate: float
    application_count: int
    ranking_score: float
    ranking_explanation: _containers.RepeatedScalarFieldContainer[str]
    feature_scores: _containers.ScalarMap[str, float]
    related_ids: _containers.RepeatedScalarFieldContainer[str]
    parent_ids: _containers.RepeatedScalarFieldContainer[str]
    child_ids: _containers.RepeatedScalarFieldContainer[str]
    source_memory: str
    collection_name: str
    partition_name: str
    def __init__(self, id: _Optional[str] = ..., type: _Optional[_Union[RetrievalType, str]] = ..., relevance_score: _Optional[float] = ..., similarity_score: _Optional[float] = ..., confidence_score: _Optional[float] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., content: _Optional[str] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., tags: _Optional[_Iterable[str]] = ..., retrieval_count: _Optional[int] = ..., success_rate: _Optional[float] = ..., application_count: _Optional[int] = ..., ranking_score: _Optional[float] = ..., ranking_explanation: _Optional[_Iterable[str]] = ..., feature_scores: _Optional[_Mapping[str, float]] = ..., related_ids: _Optional[_Iterable[str]] = ..., parent_ids: _Optional[_Iterable[str]] = ..., child_ids: _Optional[_Iterable[str]] = ..., source_memory: _Optional[str] = ..., collection_name: _Optional[str] = ..., partition_name: _Optional[str] = ...) -> None: ...

class ExecuteRetrievalRequest(_message.Message):
    __slots__ = ("request", "validate_request", "log_request", "cache_results")
    REQUEST_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_REQUEST_FIELD_NUMBER: _ClassVar[int]
    LOG_REQUEST_FIELD_NUMBER: _ClassVar[int]
    CACHE_RESULTS_FIELD_NUMBER: _ClassVar[int]
    request: RetrievalRequest
    validate_request: bool
    log_request: bool
    cache_results: bool
    def __init__(self, request: _Optional[_Union[RetrievalRequest, _Mapping]] = ..., validate_request: bool = ..., log_request: bool = ..., cache_results: bool = ...) -> None: ...

class ExecuteRetrievalResponse(_message.Message):
    __slots__ = ("request_id", "success", "message", "results", "total_results", "returned_results", "execution_time_ms", "performance_metrics", "query_expansions", "applied_filters", "query_analysis", "from_cache", "cache_timestamp", "warnings", "error_code", "error_message")
    class PerformanceMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class QueryAnalysisEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RESULTS_FIELD_NUMBER: _ClassVar[int]
    RETURNED_RESULTS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    QUERY_EXPANSIONS_FIELD_NUMBER: _ClassVar[int]
    APPLIED_FILTERS_FIELD_NUMBER: _ClassVar[int]
    QUERY_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    FROM_CACHE_FIELD_NUMBER: _ClassVar[int]
    CACHE_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    request_id: str
    success: bool
    message: str
    results: _containers.RepeatedCompositeFieldContainer[RetrievalResult]
    total_results: int
    returned_results: int
    execution_time_ms: float
    performance_metrics: _containers.ScalarMap[str, float]
    query_expansions: _containers.RepeatedScalarFieldContainer[str]
    applied_filters: _containers.RepeatedScalarFieldContainer[str]
    query_analysis: _containers.ScalarMap[str, str]
    from_cache: bool
    cache_timestamp: _timestamp_pb2.Timestamp
    warnings: _containers.RepeatedScalarFieldContainer[str]
    error_code: str
    error_message: str
    def __init__(self, request_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., results: _Optional[_Iterable[_Union[RetrievalResult, _Mapping]]] = ..., total_results: _Optional[int] = ..., returned_results: _Optional[int] = ..., execution_time_ms: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., query_expansions: _Optional[_Iterable[str]] = ..., applied_filters: _Optional[_Iterable[str]] = ..., query_analysis: _Optional[_Mapping[str, str]] = ..., from_cache: bool = ..., cache_timestamp: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., warnings: _Optional[_Iterable[str]] = ..., error_code: _Optional[str] = ..., error_message: _Optional[str] = ...) -> None: ...

class BatchRetrievalRequest(_message.Message):
    __slots__ = ("requests", "execute_in_parallel", "fail_fast", "max_concurrent", "batch_timeout_seconds", "deduplicate_results")
    REQUESTS_FIELD_NUMBER: _ClassVar[int]
    EXECUTE_IN_PARALLEL_FIELD_NUMBER: _ClassVar[int]
    FAIL_FAST_FIELD_NUMBER: _ClassVar[int]
    MAX_CONCURRENT_FIELD_NUMBER: _ClassVar[int]
    BATCH_TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    DEDUPLICATE_RESULTS_FIELD_NUMBER: _ClassVar[int]
    requests: _containers.RepeatedCompositeFieldContainer[RetrievalRequest]
    execute_in_parallel: bool
    fail_fast: bool
    max_concurrent: int
    batch_timeout_seconds: int
    deduplicate_results: bool
    def __init__(self, requests: _Optional[_Iterable[_Union[RetrievalRequest, _Mapping]]] = ..., execute_in_parallel: bool = ..., fail_fast: bool = ..., max_concurrent: _Optional[int] = ..., batch_timeout_seconds: _Optional[int] = ..., deduplicate_results: bool = ...) -> None: ...

class BatchRetrievalResponse(_message.Message):
    __slots__ = ("results", "success_count", "failure_count", "total_execution_time_ms", "success", "message", "total_unique_results", "result_frequencies")
    class ResultFrequenciesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    FAILURE_COUNT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_UNIQUE_RESULTS_FIELD_NUMBER: _ClassVar[int]
    RESULT_FREQUENCIES_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[BatchRetrievalResult]
    success_count: int
    failure_count: int
    total_execution_time_ms: float
    success: bool
    message: str
    total_unique_results: int
    result_frequencies: _containers.ScalarMap[str, int]
    def __init__(self, results: _Optional[_Iterable[_Union[BatchRetrievalResult, _Mapping]]] = ..., success_count: _Optional[int] = ..., failure_count: _Optional[int] = ..., total_execution_time_ms: _Optional[float] = ..., success: bool = ..., message: _Optional[str] = ..., total_unique_results: _Optional[int] = ..., result_frequencies: _Optional[_Mapping[str, int]] = ...) -> None: ...

class BatchRetrievalResult(_message.Message):
    __slots__ = ("request_id", "success", "message", "results", "execution_time_ms")
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    request_id: str
    success: bool
    message: str
    results: _containers.RepeatedCompositeFieldContainer[RetrievalResult]
    execution_time_ms: float
    def __init__(self, request_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., results: _Optional[_Iterable[_Union[RetrievalResult, _Mapping]]] = ..., execution_time_ms: _Optional[float] = ...) -> None: ...

class GetRetrievalRequestRequest(_message.Message):
    __slots__ = ("request_id", "include_results", "include_performance_metrics", "include_query_analysis")
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_RESULTS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_QUERY_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    request_id: str
    include_results: bool
    include_performance_metrics: bool
    include_query_analysis: bool
    def __init__(self, request_id: _Optional[str] = ..., include_results: bool = ..., include_performance_metrics: bool = ..., include_query_analysis: bool = ...) -> None: ...

class GetRetrievalRequestResponse(_message.Message):
    __slots__ = ("request", "results", "success", "message")
    REQUEST_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    request: RetrievalRequest
    results: _containers.RepeatedCompositeFieldContainer[RetrievalResult]
    success: bool
    message: str
    def __init__(self, request: _Optional[_Union[RetrievalRequest, _Mapping]] = ..., results: _Optional[_Iterable[_Union[RetrievalResult, _Mapping]]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class ListRetrievalRequestsRequest(_message.Message):
    __slots__ = ("type_filter", "source_service_filter", "session_id_filter", "user_id_filter", "created_after", "created_before", "successful_only", "failed_only", "from_cache_only", "max_execution_time_ms", "min_result_count", "text_search", "limit", "offset", "sort_by", "sort_descending")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    SUCCESSFUL_ONLY_FIELD_NUMBER: _ClassVar[int]
    FAILED_ONLY_FIELD_NUMBER: _ClassVar[int]
    FROM_CACHE_ONLY_FIELD_NUMBER: _ClassVar[int]
    MAX_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MIN_RESULT_COUNT_FIELD_NUMBER: _ClassVar[int]
    TEXT_SEARCH_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    SORT_BY_FIELD_NUMBER: _ClassVar[int]
    SORT_DESCENDING_FIELD_NUMBER: _ClassVar[int]
    type_filter: RetrievalType
    source_service_filter: str
    session_id_filter: str
    user_id_filter: str
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    successful_only: bool
    failed_only: bool
    from_cache_only: bool
    max_execution_time_ms: float
    min_result_count: int
    text_search: str
    limit: int
    offset: int
    sort_by: str
    sort_descending: bool
    def __init__(self, type_filter: _Optional[_Union[RetrievalType, str]] = ..., source_service_filter: _Optional[str] = ..., session_id_filter: _Optional[str] = ..., user_id_filter: _Optional[str] = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., successful_only: bool = ..., failed_only: bool = ..., from_cache_only: bool = ..., max_execution_time_ms: _Optional[float] = ..., min_result_count: _Optional[int] = ..., text_search: _Optional[str] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ..., sort_by: _Optional[str] = ..., sort_descending: bool = ...) -> None: ...

class ListRetrievalRequestsResponse(_message.Message):
    __slots__ = ("requests", "total_count", "success", "message", "returned_count", "next_offset", "has_more")
    REQUESTS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RETURNED_COUNT_FIELD_NUMBER: _ClassVar[int]
    NEXT_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    requests: _containers.RepeatedCompositeFieldContainer[RetrievalRequest]
    total_count: int
    success: bool
    message: str
    returned_count: int
    next_offset: int
    has_more: bool
    def __init__(self, requests: _Optional[_Iterable[_Union[RetrievalRequest, _Mapping]]] = ..., total_count: _Optional[int] = ..., success: bool = ..., message: _Optional[str] = ..., returned_count: _Optional[int] = ..., next_offset: _Optional[int] = ..., has_more: bool = ...) -> None: ...

class GetRetrievalStatisticsRequest(_message.Message):
    __slots__ = ("type_filter", "source_service_filter", "start_time", "end_time", "include_performance_metrics", "include_success_rates", "include_query_analysis", "include_temporal_trends", "include_result_analysis")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SUCCESS_RATES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_QUERY_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TEMPORAL_TRENDS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_RESULT_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    type_filter: RetrievalType
    source_service_filter: str
    start_time: _timestamp_pb2.Timestamp
    end_time: _timestamp_pb2.Timestamp
    include_performance_metrics: bool
    include_success_rates: bool
    include_query_analysis: bool
    include_temporal_trends: bool
    include_result_analysis: bool
    def __init__(self, type_filter: _Optional[_Union[RetrievalType, str]] = ..., source_service_filter: _Optional[str] = ..., start_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., include_performance_metrics: bool = ..., include_success_rates: bool = ..., include_query_analysis: bool = ..., include_temporal_trends: bool = ..., include_result_analysis: bool = ...) -> None: ...

class GetRetrievalStatisticsResponse(_message.Message):
    __slots__ = ("statistics", "success", "message")
    STATISTICS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    statistics: RetrievalStatistics
    success: bool
    message: str
    def __init__(self, statistics: _Optional[_Union[RetrievalStatistics, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class RetrievalStatistics(_message.Message):
    __slots__ = ("total_retrievals", "retrievals_by_type", "retrievals_by_service", "retrievals_by_user", "overall_success_rate", "success_rate_by_type", "average_execution_time_ms", "median_execution_time_ms", "p95_execution_time_ms", "average_results_per_request", "average_relevance_score", "average_similarity_score", "result_count_distribution", "query_types", "query_lengths", "common_queries", "failed_queries", "cache_hits", "cache_misses", "cache_hit_rate", "retrievals_over_time", "success_rate_over_time", "execution_time_over_time", "top_users", "average_results_by_user", "success_rate_by_user")
    class RetrievalsByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class RetrievalsByServiceEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class RetrievalsByUserEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class SuccessRateByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ResultCountDistributionEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class QueryTypesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class QueryLengthsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class RetrievalsOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class SuccessRateOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ExecutionTimeOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class TopUsersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class AverageResultsByUserEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class SuccessRateByUserEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    TOTAL_RETRIEVALS_FIELD_NUMBER: _ClassVar[int]
    RETRIEVALS_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    RETRIEVALS_BY_SERVICE_FIELD_NUMBER: _ClassVar[int]
    RETRIEVALS_BY_USER_FIELD_NUMBER: _ClassVar[int]
    OVERALL_SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEDIAN_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P95_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_RESULTS_PER_REQUEST_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_RELEVANCE_SCORE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_SIMILARITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    RESULT_COUNT_DISTRIBUTION_FIELD_NUMBER: _ClassVar[int]
    QUERY_TYPES_FIELD_NUMBER: _ClassVar[int]
    QUERY_LENGTHS_FIELD_NUMBER: _ClassVar[int]
    COMMON_QUERIES_FIELD_NUMBER: _ClassVar[int]
    FAILED_QUERIES_FIELD_NUMBER: _ClassVar[int]
    CACHE_HITS_FIELD_NUMBER: _ClassVar[int]
    CACHE_MISSES_FIELD_NUMBER: _ClassVar[int]
    CACHE_HIT_RATE_FIELD_NUMBER: _ClassVar[int]
    RETRIEVALS_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    TOP_USERS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_RESULTS_BY_USER_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_BY_USER_FIELD_NUMBER: _ClassVar[int]
    total_retrievals: int
    retrievals_by_type: _containers.ScalarMap[str, int]
    retrievals_by_service: _containers.ScalarMap[str, int]
    retrievals_by_user: _containers.ScalarMap[str, int]
    overall_success_rate: float
    success_rate_by_type: _containers.ScalarMap[str, float]
    average_execution_time_ms: float
    median_execution_time_ms: float
    p95_execution_time_ms: float
    average_results_per_request: float
    average_relevance_score: float
    average_similarity_score: float
    result_count_distribution: _containers.ScalarMap[str, int]
    query_types: _containers.ScalarMap[str, int]
    query_lengths: _containers.ScalarMap[str, int]
    common_queries: _containers.RepeatedScalarFieldContainer[str]
    failed_queries: _containers.RepeatedScalarFieldContainer[str]
    cache_hits: int
    cache_misses: int
    cache_hit_rate: float
    retrievals_over_time: _containers.ScalarMap[str, int]
    success_rate_over_time: _containers.ScalarMap[str, float]
    execution_time_over_time: _containers.ScalarMap[str, float]
    top_users: _containers.ScalarMap[str, int]
    average_results_by_user: _containers.ScalarMap[str, float]
    success_rate_by_user: _containers.ScalarMap[str, float]
    def __init__(self, total_retrievals: _Optional[int] = ..., retrievals_by_type: _Optional[_Mapping[str, int]] = ..., retrievals_by_service: _Optional[_Mapping[str, int]] = ..., retrievals_by_user: _Optional[_Mapping[str, int]] = ..., overall_success_rate: _Optional[float] = ..., success_rate_by_type: _Optional[_Mapping[str, float]] = ..., average_execution_time_ms: _Optional[float] = ..., median_execution_time_ms: _Optional[float] = ..., p95_execution_time_ms: _Optional[float] = ..., average_results_per_request: _Optional[float] = ..., average_relevance_score: _Optional[float] = ..., average_similarity_score: _Optional[float] = ..., result_count_distribution: _Optional[_Mapping[str, int]] = ..., query_types: _Optional[_Mapping[str, int]] = ..., query_lengths: _Optional[_Mapping[str, int]] = ..., common_queries: _Optional[_Iterable[str]] = ..., failed_queries: _Optional[_Iterable[str]] = ..., cache_hits: _Optional[int] = ..., cache_misses: _Optional[int] = ..., cache_hit_rate: _Optional[float] = ..., retrievals_over_time: _Optional[_Mapping[str, int]] = ..., success_rate_over_time: _Optional[_Mapping[str, float]] = ..., execution_time_over_time: _Optional[_Mapping[str, float]] = ..., top_users: _Optional[_Mapping[str, int]] = ..., average_results_by_user: _Optional[_Mapping[str, float]] = ..., success_rate_by_user: _Optional[_Mapping[str, float]] = ...) -> None: ...
