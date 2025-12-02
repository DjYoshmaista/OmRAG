import datetime

from google.protobuf import timestamp_pb2 as _timestamp_pb2
import omrag_common_pb2 as _omrag_common_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class Principle(_message.Message):
    __slots__ = ("id", "created_at", "updated_at", "title", "description", "category", "domain", "confidence", "quality_score", "episode_count", "consolidation_strength", "parent_principle_ids", "child_principle_ids", "related_principle_ids", "applicable_contexts", "tags", "metadata", "embedding", "retrieval_count", "application_count", "success_rate", "version", "is_active", "is_archived", "archived_at", "source_episode_ids", "synthesis_method", "synthesis_metrics")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class SynthesisMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    EPISODE_COUNT_FIELD_NUMBER: _ClassVar[int]
    CONSOLIDATION_STRENGTH_FIELD_NUMBER: _ClassVar[int]
    PARENT_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    CHILD_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    RELATED_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    APPLICABLE_CONTEXTS_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    EMBEDDING_FIELD_NUMBER: _ClassVar[int]
    RETRIEVAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    APPLICATION_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    IS_ACTIVE_FIELD_NUMBER: _ClassVar[int]
    IS_ARCHIVED_FIELD_NUMBER: _ClassVar[int]
    ARCHIVED_AT_FIELD_NUMBER: _ClassVar[int]
    SOURCE_EPISODE_IDS_FIELD_NUMBER: _ClassVar[int]
    SYNTHESIS_METHOD_FIELD_NUMBER: _ClassVar[int]
    SYNTHESIS_METRICS_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    title: str
    description: str
    category: str
    domain: str
    confidence: float
    quality_score: float
    episode_count: int
    consolidation_strength: float
    parent_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    child_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    related_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    applicable_contexts: _containers.RepeatedScalarFieldContainer[str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    metadata: _containers.ScalarMap[str, str]
    embedding: _containers.RepeatedScalarFieldContainer[float]
    retrieval_count: int
    application_count: int
    success_rate: float
    version: int
    is_active: bool
    is_archived: bool
    archived_at: _timestamp_pb2.Timestamp
    source_episode_ids: _containers.RepeatedScalarFieldContainer[str]
    synthesis_method: str
    synthesis_metrics: _containers.ScalarMap[str, float]
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., confidence: _Optional[float] = ..., quality_score: _Optional[float] = ..., episode_count: _Optional[int] = ..., consolidation_strength: _Optional[float] = ..., parent_principle_ids: _Optional[_Iterable[str]] = ..., child_principle_ids: _Optional[_Iterable[str]] = ..., related_principle_ids: _Optional[_Iterable[str]] = ..., applicable_contexts: _Optional[_Iterable[str]] = ..., tags: _Optional[_Iterable[str]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., embedding: _Optional[_Iterable[float]] = ..., retrieval_count: _Optional[int] = ..., application_count: _Optional[int] = ..., success_rate: _Optional[float] = ..., version: _Optional[int] = ..., is_active: bool = ..., is_archived: bool = ..., archived_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., source_episode_ids: _Optional[_Iterable[str]] = ..., synthesis_method: _Optional[str] = ..., synthesis_metrics: _Optional[_Mapping[str, float]] = ...) -> None: ...

class PrincipleFilter(_message.Message):
    __slots__ = ("active_only", "exclude_archived", "categories", "domains", "tags", "min_confidence", "min_quality_score", "min_episode_count", "min_retrieval_count", "min_success_rate", "created_after", "created_before", "updated_after", "parent_principle_ids", "source_episode_ids", "text_search", "limit", "offset")
    ACTIVE_ONLY_FIELD_NUMBER: _ClassVar[int]
    EXCLUDE_ARCHIVED_FIELD_NUMBER: _ClassVar[int]
    CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    DOMAINS_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    MIN_CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    MIN_QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    MIN_EPISODE_COUNT_FIELD_NUMBER: _ClassVar[int]
    MIN_RETRIEVAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    MIN_SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    PARENT_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_EPISODE_IDS_FIELD_NUMBER: _ClassVar[int]
    TEXT_SEARCH_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    active_only: bool
    exclude_archived: bool
    categories: _containers.RepeatedScalarFieldContainer[str]
    domains: _containers.RepeatedScalarFieldContainer[str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    min_confidence: float
    min_quality_score: float
    min_episode_count: int
    min_retrieval_count: int
    min_success_rate: float
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    updated_after: _timestamp_pb2.Timestamp
    parent_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    source_episode_ids: _containers.RepeatedScalarFieldContainer[str]
    text_search: str
    limit: int
    offset: int
    def __init__(self, active_only: bool = ..., exclude_archived: bool = ..., categories: _Optional[_Iterable[str]] = ..., domains: _Optional[_Iterable[str]] = ..., tags: _Optional[_Iterable[str]] = ..., min_confidence: _Optional[float] = ..., min_quality_score: _Optional[float] = ..., min_episode_count: _Optional[int] = ..., min_retrieval_count: _Optional[int] = ..., min_success_rate: _Optional[float] = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., parent_principle_ids: _Optional[_Iterable[str]] = ..., source_episode_ids: _Optional[_Iterable[str]] = ..., text_search: _Optional[str] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ...) -> None: ...

class StorePrincipleRequest(_message.Message):
    __slots__ = ("principle", "auto_generate_embedding", "validate_relationships", "check_duplicates")
    PRINCIPLE_FIELD_NUMBER: _ClassVar[int]
    AUTO_GENERATE_EMBEDDING_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_RELATIONSHIPS_FIELD_NUMBER: _ClassVar[int]
    CHECK_DUPLICATES_FIELD_NUMBER: _ClassVar[int]
    principle: Principle
    auto_generate_embedding: bool
    validate_relationships: bool
    check_duplicates: bool
    def __init__(self, principle: _Optional[_Union[Principle, _Mapping]] = ..., auto_generate_embedding: bool = ..., validate_relationships: bool = ..., check_duplicates: bool = ...) -> None: ...

class StorePrincipleResponse(_message.Message):
    __slots__ = ("principle_id", "success", "message", "warnings", "generated_embedding", "duplicate_principle_ids", "similarity_scores")
    class SimilarityScoresEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    PRINCIPLE_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    GENERATED_EMBEDDING_FIELD_NUMBER: _ClassVar[int]
    DUPLICATE_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    SIMILARITY_SCORES_FIELD_NUMBER: _ClassVar[int]
    principle_id: str
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    generated_embedding: _containers.RepeatedScalarFieldContainer[float]
    duplicate_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    similarity_scores: _containers.ScalarMap[str, float]
    def __init__(self, principle_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., generated_embedding: _Optional[_Iterable[float]] = ..., duplicate_principle_ids: _Optional[_Iterable[str]] = ..., similarity_scores: _Optional[_Mapping[str, float]] = ...) -> None: ...

class GetPrincipleRequest(_message.Message):
    __slots__ = ("principle_id", "include_relationships", "include_metadata", "include_usage_stats")
    PRINCIPLE_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_RELATIONSHIPS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_METADATA_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_USAGE_STATS_FIELD_NUMBER: _ClassVar[int]
    principle_id: str
    include_relationships: bool
    include_metadata: bool
    include_usage_stats: bool
    def __init__(self, principle_id: _Optional[str] = ..., include_relationships: bool = ..., include_metadata: bool = ..., include_usage_stats: bool = ...) -> None: ...

class GetPrincipleResponse(_message.Message):
    __slots__ = ("principle", "related_principles", "success", "message")
    PRINCIPLE_FIELD_NUMBER: _ClassVar[int]
    RELATED_PRINCIPLES_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    principle: Principle
    related_principles: _containers.RepeatedCompositeFieldContainer[Principle]
    success: bool
    message: str
    def __init__(self, principle: _Optional[_Union[Principle, _Mapping]] = ..., related_principles: _Optional[_Iterable[_Union[Principle, _Mapping]]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class SearchPrinciplesRequest(_message.Message):
    __slots__ = ("text_query", "filter", "limit", "similarity_threshold", "include_archived", "sort_by_relevance")
    TEXT_QUERY_FIELD_NUMBER: _ClassVar[int]
    FILTER_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    SIMILARITY_THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ARCHIVED_FIELD_NUMBER: _ClassVar[int]
    SORT_BY_RELEVANCE_FIELD_NUMBER: _ClassVar[int]
    text_query: str
    filter: PrincipleFilter
    limit: int
    similarity_threshold: float
    include_archived: bool
    sort_by_relevance: bool
    def __init__(self, text_query: _Optional[str] = ..., filter: _Optional[_Union[PrincipleFilter, _Mapping]] = ..., limit: _Optional[int] = ..., similarity_threshold: _Optional[float] = ..., include_archived: bool = ..., sort_by_relevance: bool = ...) -> None: ...

class SearchPrinciplesResponse(_message.Message):
    __slots__ = ("results", "total_results", "success", "message", "search_time_ms", "search_metrics")
    class SearchMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RESULTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    SEARCH_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    SEARCH_METRICS_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[PrincipleSearchResult]
    total_results: int
    success: bool
    message: str
    search_time_ms: float
    search_metrics: _containers.ScalarMap[str, float]
    def __init__(self, results: _Optional[_Iterable[_Union[PrincipleSearchResult, _Mapping]]] = ..., total_results: _Optional[int] = ..., success: bool = ..., message: _Optional[str] = ..., search_time_ms: _Optional[float] = ..., search_metrics: _Optional[_Mapping[str, float]] = ...) -> None: ...

class PrincipleSearchResult(_message.Message):
    __slots__ = ("principle", "similarity_score", "relevance_score", "matched_fields", "field_scores")
    class FieldScoresEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    PRINCIPLE_FIELD_NUMBER: _ClassVar[int]
    SIMILARITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    RELEVANCE_SCORE_FIELD_NUMBER: _ClassVar[int]
    MATCHED_FIELDS_FIELD_NUMBER: _ClassVar[int]
    FIELD_SCORES_FIELD_NUMBER: _ClassVar[int]
    principle: Principle
    similarity_score: float
    relevance_score: float
    matched_fields: _containers.RepeatedScalarFieldContainer[str]
    field_scores: _containers.ScalarMap[str, float]
    def __init__(self, principle: _Optional[_Union[Principle, _Mapping]] = ..., similarity_score: _Optional[float] = ..., relevance_score: _Optional[float] = ..., matched_fields: _Optional[_Iterable[str]] = ..., field_scores: _Optional[_Mapping[str, float]] = ...) -> None: ...

class UpdatePrincipleRequest(_message.Message):
    __slots__ = ("principle_id", "title", "description", "category", "domain", "confidence", "quality_score", "tags", "metadata", "is_active", "update_embedding", "update_timestamp", "validate_relationships")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    PRINCIPLE_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    IS_ACTIVE_FIELD_NUMBER: _ClassVar[int]
    UPDATE_EMBEDDING_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_RELATIONSHIPS_FIELD_NUMBER: _ClassVar[int]
    principle_id: str
    title: str
    description: str
    category: str
    domain: str
    confidence: float
    quality_score: float
    tags: _containers.RepeatedScalarFieldContainer[str]
    metadata: _containers.ScalarMap[str, str]
    is_active: bool
    update_embedding: bool
    update_timestamp: bool
    validate_relationships: bool
    def __init__(self, principle_id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., confidence: _Optional[float] = ..., quality_score: _Optional[float] = ..., tags: _Optional[_Iterable[str]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., is_active: bool = ..., update_embedding: bool = ..., update_timestamp: bool = ..., validate_relationships: bool = ...) -> None: ...

class UpdatePrincipleResponse(_message.Message):
    __slots__ = ("updated_principle", "success", "message", "warnings")
    UPDATED_PRINCIPLE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    updated_principle: Principle
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, updated_principle: _Optional[_Union[Principle, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ...) -> None: ...

class DeletePrincipleRequest(_message.Message):
    __slots__ = ("principle_id", "soft_delete", "cascade_delete", "reason")
    PRINCIPLE_ID_FIELD_NUMBER: _ClassVar[int]
    SOFT_DELETE_FIELD_NUMBER: _ClassVar[int]
    CASCADE_DELETE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    principle_id: str
    soft_delete: bool
    cascade_delete: bool
    reason: str
    def __init__(self, principle_id: _Optional[str] = ..., soft_delete: bool = ..., cascade_delete: bool = ..., reason: _Optional[str] = ...) -> None: ...

class DeletePrincipleResponse(_message.Message):
    __slots__ = ("success", "message", "deleted_principle_ids", "deleted_count")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    DELETED_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    DELETED_COUNT_FIELD_NUMBER: _ClassVar[int]
    success: bool
    message: str
    deleted_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    deleted_count: int
    def __init__(self, success: bool = ..., message: _Optional[str] = ..., deleted_principle_ids: _Optional[_Iterable[str]] = ..., deleted_count: _Optional[int] = ...) -> None: ...

class BatchStorePrinciplesRequest(_message.Message):
    __slots__ = ("principles", "auto_generate_embeddings", "check_duplicates", "validate_relationships", "batch_size")
    PRINCIPLES_FIELD_NUMBER: _ClassVar[int]
    AUTO_GENERATE_EMBEDDINGS_FIELD_NUMBER: _ClassVar[int]
    CHECK_DUPLICATES_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_RELATIONSHIPS_FIELD_NUMBER: _ClassVar[int]
    BATCH_SIZE_FIELD_NUMBER: _ClassVar[int]
    principles: _containers.RepeatedCompositeFieldContainer[Principle]
    auto_generate_embeddings: bool
    check_duplicates: bool
    validate_relationships: bool
    batch_size: int
    def __init__(self, principles: _Optional[_Iterable[_Union[Principle, _Mapping]]] = ..., auto_generate_embeddings: bool = ..., check_duplicates: bool = ..., validate_relationships: bool = ..., batch_size: _Optional[int] = ...) -> None: ...

class BatchStorePrinciplesResponse(_message.Message):
    __slots__ = ("results", "success_count", "failure_count", "total_time_ms", "success", "message")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    FAILURE_COUNT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[BatchStoreResult]
    success_count: int
    failure_count: int
    total_time_ms: float
    success: bool
    message: str
    def __init__(self, results: _Optional[_Iterable[_Union[BatchStoreResult, _Mapping]]] = ..., success_count: _Optional[int] = ..., failure_count: _Optional[int] = ..., total_time_ms: _Optional[float] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class BatchStoreResult(_message.Message):
    __slots__ = ("principle_id", "success", "message", "warnings")
    PRINCIPLE_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    principle_id: str
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, principle_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ...) -> None: ...

class GetPrincipleStatisticsRequest(_message.Message):
    __slots__ = ("filter", "include_usage_stats", "include_quality_metrics", "include_temporal_data")
    FILTER_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_USAGE_STATS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_QUALITY_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TEMPORAL_DATA_FIELD_NUMBER: _ClassVar[int]
    filter: PrincipleFilter
    include_usage_stats: bool
    include_quality_metrics: bool
    include_temporal_data: bool
    def __init__(self, filter: _Optional[_Union[PrincipleFilter, _Mapping]] = ..., include_usage_stats: bool = ..., include_quality_metrics: bool = ..., include_temporal_data: bool = ...) -> None: ...

class GetPrincipleStatisticsResponse(_message.Message):
    __slots__ = ("statistics", "success", "message")
    STATISTICS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    statistics: PrincipleStatistics
    success: bool
    message: str
    def __init__(self, statistics: _Optional[_Union[PrincipleStatistics, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class PrincipleStatistics(_message.Message):
    __slots__ = ("total_principles", "active_principles", "archived_principles", "category_counts", "domain_counts", "average_confidence", "average_quality_score", "high_quality_count", "total_retrievals", "total_applications", "average_success_rate", "creation_timeline", "usage_timeline", "total_relationships", "average_relationships_per_principle")
    class CategoryCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class DomainCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class CreationTimelineEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class UsageTimelineEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    TOTAL_PRINCIPLES_FIELD_NUMBER: _ClassVar[int]
    ACTIVE_PRINCIPLES_FIELD_NUMBER: _ClassVar[int]
    ARCHIVED_PRINCIPLES_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_COUNTS_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_COUNTS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    HIGH_QUALITY_COUNT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RETRIEVALS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_APPLICATIONS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    CREATION_TIMELINE_FIELD_NUMBER: _ClassVar[int]
    USAGE_TIMELINE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RELATIONSHIPS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_RELATIONSHIPS_PER_PRINCIPLE_FIELD_NUMBER: _ClassVar[int]
    total_principles: int
    active_principles: int
    archived_principles: int
    category_counts: _containers.ScalarMap[str, int]
    domain_counts: _containers.ScalarMap[str, int]
    average_confidence: float
    average_quality_score: float
    high_quality_count: int
    total_retrievals: int
    total_applications: int
    average_success_rate: float
    creation_timeline: _containers.ScalarMap[str, int]
    usage_timeline: _containers.ScalarMap[str, int]
    total_relationships: int
    average_relationships_per_principle: float
    def __init__(self, total_principles: _Optional[int] = ..., active_principles: _Optional[int] = ..., archived_principles: _Optional[int] = ..., category_counts: _Optional[_Mapping[str, int]] = ..., domain_counts: _Optional[_Mapping[str, int]] = ..., average_confidence: _Optional[float] = ..., average_quality_score: _Optional[float] = ..., high_quality_count: _Optional[int] = ..., total_retrievals: _Optional[int] = ..., total_applications: _Optional[int] = ..., average_success_rate: _Optional[float] = ..., creation_timeline: _Optional[_Mapping[str, int]] = ..., usage_timeline: _Optional[_Mapping[str, int]] = ..., total_relationships: _Optional[int] = ..., average_relationships_per_principle: _Optional[float] = ...) -> None: ...
