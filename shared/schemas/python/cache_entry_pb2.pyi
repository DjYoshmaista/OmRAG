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

class CacheType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CACHE_TYPE_UNSPECIFIED: _ClassVar[CacheType]
    CACHE_TYPE_QUERY_RESULT: _ClassVar[CacheType]
    CACHE_TYPE_COMPUTATION_RESULT: _ClassVar[CacheType]
    CACHE_TYPE_EMBEDDING: _ClassVar[CacheType]
    CACHE_TYPE_SIMILARITY_RESULT: _ClassVar[CacheType]
    CACHE_TYPE_PLAN: _ClassVar[CacheType]
    CACHE_TYPE_EXECUTION_RESULT: _ClassVar[CacheType]
    CACHE_TYPE_PRINCIPLE: _ClassVar[CacheType]
    CACHE_TYPE_EPISODE: _ClassVar[CacheType]
    CACHE_TYPE_WORKING_STATE: _ClassVar[CacheType]
    CACHE_TYPE_CONFIGURATION: _ClassVar[CacheType]
    CACHE_TYPE_MODEL_OUTPUT: _ClassVar[CacheType]
    CACHE_TYPE_API_RESPONSE: _ClassVar[CacheType]
    CACHE_TYPE_FILE_CONTENT: _ClassVar[CacheType]
    CACHE_TYPE_USER_DATA: _ClassVar[CacheType]
    CACHE_TYPE_SESSION_DATA: _ClassVar[CacheType]

class CachePriority(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CACHE_PRIORITY_UNSPECIFIED: _ClassVar[CachePriority]
    CACHE_PRIORITY_CRITICAL: _ClassVar[CachePriority]
    CACHE_PRIORITY_HIGH: _ClassVar[CachePriority]
    CACHE_PRIORITY_MEDIUM: _ClassVar[CachePriority]
    CACHE_PRIORITY_LOW: _ClassVar[CachePriority]
    CACHE_PRIORITY_TEMPORARY: _ClassVar[CachePriority]

class EvictionPolicy(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    EVICTION_POLICY_UNSPECIFIED: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_LRU: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_LFU: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_FIFO: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_LIFO: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_RANDOM: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_TTL: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_SIZE_BASED: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_ADAPTIVE: _ClassVar[EvictionPolicy]
    EVICTION_POLICY_LEARNED: _ClassVar[EvictionPolicy]

class CacheStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    CACHE_STATUS_UNSPECIFIED: _ClassVar[CacheStatus]
    CACHE_STATUS_CREATING: _ClassVar[CacheStatus]
    CACHE_STATUS_ACTIVE: _ClassVar[CacheStatus]
    CACHE_STATUS_EXPIRED: _ClassVar[CacheStatus]
    CACHE_STATUS_EVICTED: _ClassVar[CacheStatus]
    CACHE_STATUS_INVALID: _ClassVar[CacheStatus]
    CACHE_STATUS_UPDATING: _ClassVar[CacheStatus]
    CACHE_STATUS_LOCKED: _ClassVar[CacheStatus]
    CACHE_STATUS_ARCHIVED: _ClassVar[CacheStatus]
    CACHE_STATUS_ERROR: _ClassVar[CacheStatus]

class WarmingStrategy(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    WARMING_STRATEGY_UNSPECIFIED: _ClassVar[WarmingStrategy]
    WARMING_STRATEGY_SEQUENTIAL: _ClassVar[WarmingStrategy]
    WARMING_STRATEGY_PARALLEL: _ClassVar[WarmingStrategy]
    WARMING_STRATEGY_PRIORITY_BASED: _ClassVar[WarmingStrategy]
    WARMING_STRATEGY_ACCESS_PATTERN_BASED: _ClassVar[WarmingStrategy]
    WARMING_STRATEGY_ML_PREDICTIVE: _ClassVar[WarmingStrategy]
    WARMING_STRATEGY_HYBRID: _ClassVar[WarmingStrategy]
CACHE_TYPE_UNSPECIFIED: CacheType
CACHE_TYPE_QUERY_RESULT: CacheType
CACHE_TYPE_COMPUTATION_RESULT: CacheType
CACHE_TYPE_EMBEDDING: CacheType
CACHE_TYPE_SIMILARITY_RESULT: CacheType
CACHE_TYPE_PLAN: CacheType
CACHE_TYPE_EXECUTION_RESULT: CacheType
CACHE_TYPE_PRINCIPLE: CacheType
CACHE_TYPE_EPISODE: CacheType
CACHE_TYPE_WORKING_STATE: CacheType
CACHE_TYPE_CONFIGURATION: CacheType
CACHE_TYPE_MODEL_OUTPUT: CacheType
CACHE_TYPE_API_RESPONSE: CacheType
CACHE_TYPE_FILE_CONTENT: CacheType
CACHE_TYPE_USER_DATA: CacheType
CACHE_TYPE_SESSION_DATA: CacheType
CACHE_PRIORITY_UNSPECIFIED: CachePriority
CACHE_PRIORITY_CRITICAL: CachePriority
CACHE_PRIORITY_HIGH: CachePriority
CACHE_PRIORITY_MEDIUM: CachePriority
CACHE_PRIORITY_LOW: CachePriority
CACHE_PRIORITY_TEMPORARY: CachePriority
EVICTION_POLICY_UNSPECIFIED: EvictionPolicy
EVICTION_POLICY_LRU: EvictionPolicy
EVICTION_POLICY_LFU: EvictionPolicy
EVICTION_POLICY_FIFO: EvictionPolicy
EVICTION_POLICY_LIFO: EvictionPolicy
EVICTION_POLICY_RANDOM: EvictionPolicy
EVICTION_POLICY_TTL: EvictionPolicy
EVICTION_POLICY_SIZE_BASED: EvictionPolicy
EVICTION_POLICY_ADAPTIVE: EvictionPolicy
EVICTION_POLICY_LEARNED: EvictionPolicy
CACHE_STATUS_UNSPECIFIED: CacheStatus
CACHE_STATUS_CREATING: CacheStatus
CACHE_STATUS_ACTIVE: CacheStatus
CACHE_STATUS_EXPIRED: CacheStatus
CACHE_STATUS_EVICTED: CacheStatus
CACHE_STATUS_INVALID: CacheStatus
CACHE_STATUS_UPDATING: CacheStatus
CACHE_STATUS_LOCKED: CacheStatus
CACHE_STATUS_ARCHIVED: CacheStatus
CACHE_STATUS_ERROR: CacheStatus
WARMING_STRATEGY_UNSPECIFIED: WarmingStrategy
WARMING_STRATEGY_SEQUENTIAL: WarmingStrategy
WARMING_STRATEGY_PARALLEL: WarmingStrategy
WARMING_STRATEGY_PRIORITY_BASED: WarmingStrategy
WARMING_STRATEGY_ACCESS_PATTERN_BASED: WarmingStrategy
WARMING_STRATEGY_ML_PREDICTIVE: WarmingStrategy
WARMING_STRATEGY_HYBRID: WarmingStrategy

class CacheEntry(_message.Message):
    __slots__ = ("id", "created_at", "updated_at", "expires_at", "last_accessed", "type", "category", "domain", "tags", "key", "value", "value_type", "value_size_bytes", "metadata", "source_service", "session_id", "user_id", "access_count", "access_frequency", "access_by_hour", "access_by_day", "hit_rate", "average_access_time_ms", "cache_misses", "cache_hits", "priority", "eviction_policy", "is_pinned", "is_warm", "is_compressed", "depends_on", "dependents", "parent_entry_id", "checksum", "version", "is_valid", "validation_error", "status", "status_reason", "status_history", "memory_usage_bytes", "storage_cost", "replication_count", "predicted_access_probability", "access_pattern_score", "optimization_suggestions", "learning_metrics")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class AccessByHourEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class AccessByDayEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class LearningMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    ID_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    UPDATED_AT_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    LAST_ACCESSED_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    KEY_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    VALUE_TYPE_FIELD_NUMBER: _ClassVar[int]
    VALUE_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    ACCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    ACCESS_FREQUENCY_FIELD_NUMBER: _ClassVar[int]
    ACCESS_BY_HOUR_FIELD_NUMBER: _ClassVar[int]
    ACCESS_BY_DAY_FIELD_NUMBER: _ClassVar[int]
    HIT_RATE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_ACCESS_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    CACHE_MISSES_FIELD_NUMBER: _ClassVar[int]
    CACHE_HITS_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    EVICTION_POLICY_FIELD_NUMBER: _ClassVar[int]
    IS_PINNED_FIELD_NUMBER: _ClassVar[int]
    IS_WARM_FIELD_NUMBER: _ClassVar[int]
    IS_COMPRESSED_FIELD_NUMBER: _ClassVar[int]
    DEPENDS_ON_FIELD_NUMBER: _ClassVar[int]
    DEPENDENTS_FIELD_NUMBER: _ClassVar[int]
    PARENT_ENTRY_ID_FIELD_NUMBER: _ClassVar[int]
    CHECKSUM_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    IS_VALID_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_ERROR_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    STATUS_REASON_FIELD_NUMBER: _ClassVar[int]
    STATUS_HISTORY_FIELD_NUMBER: _ClassVar[int]
    MEMORY_USAGE_BYTES_FIELD_NUMBER: _ClassVar[int]
    STORAGE_COST_FIELD_NUMBER: _ClassVar[int]
    REPLICATION_COUNT_FIELD_NUMBER: _ClassVar[int]
    PREDICTED_ACCESS_PROBABILITY_FIELD_NUMBER: _ClassVar[int]
    ACCESS_PATTERN_SCORE_FIELD_NUMBER: _ClassVar[int]
    OPTIMIZATION_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    LEARNING_METRICS_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    expires_at: _timestamp_pb2.Timestamp
    last_accessed: _timestamp_pb2.Timestamp
    type: CacheType
    category: str
    domain: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    key: str
    value: bytes
    value_type: str
    value_size_bytes: int
    metadata: _containers.ScalarMap[str, str]
    source_service: str
    session_id: str
    user_id: str
    access_count: int
    access_frequency: float
    access_by_hour: _containers.ScalarMap[str, int]
    access_by_day: _containers.ScalarMap[str, int]
    hit_rate: float
    average_access_time_ms: float
    cache_misses: int
    cache_hits: int
    priority: CachePriority
    eviction_policy: EvictionPolicy
    is_pinned: bool
    is_warm: bool
    is_compressed: bool
    depends_on: _containers.RepeatedScalarFieldContainer[str]
    dependents: _containers.RepeatedScalarFieldContainer[str]
    parent_entry_id: str
    checksum: str
    version: str
    is_valid: bool
    validation_error: str
    status: CacheStatus
    status_reason: str
    status_history: _containers.RepeatedCompositeFieldContainer[CacheStatusTransition]
    memory_usage_bytes: int
    storage_cost: float
    replication_count: int
    predicted_access_probability: float
    access_pattern_score: float
    optimization_suggestions: _containers.RepeatedScalarFieldContainer[str]
    learning_metrics: _containers.ScalarMap[str, float]
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., expires_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., last_accessed: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., type: _Optional[_Union[CacheType, str]] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., key: _Optional[str] = ..., value: _Optional[bytes] = ..., value_type: _Optional[str] = ..., value_size_bytes: _Optional[int] = ..., metadata: _Optional[_Mapping[str, str]] = ..., source_service: _Optional[str] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., access_count: _Optional[int] = ..., access_frequency: _Optional[float] = ..., access_by_hour: _Optional[_Mapping[str, int]] = ..., access_by_day: _Optional[_Mapping[str, int]] = ..., hit_rate: _Optional[float] = ..., average_access_time_ms: _Optional[float] = ..., cache_misses: _Optional[int] = ..., cache_hits: _Optional[int] = ..., priority: _Optional[_Union[CachePriority, str]] = ..., eviction_policy: _Optional[_Union[EvictionPolicy, str]] = ..., is_pinned: bool = ..., is_warm: bool = ..., is_compressed: bool = ..., depends_on: _Optional[_Iterable[str]] = ..., dependents: _Optional[_Iterable[str]] = ..., parent_entry_id: _Optional[str] = ..., checksum: _Optional[str] = ..., version: _Optional[str] = ..., is_valid: bool = ..., validation_error: _Optional[str] = ..., status: _Optional[_Union[CacheStatus, str]] = ..., status_reason: _Optional[str] = ..., status_history: _Optional[_Iterable[_Union[CacheStatusTransition, _Mapping]]] = ..., memory_usage_bytes: _Optional[int] = ..., storage_cost: _Optional[float] = ..., replication_count: _Optional[int] = ..., predicted_access_probability: _Optional[float] = ..., access_pattern_score: _Optional[float] = ..., optimization_suggestions: _Optional[_Iterable[str]] = ..., learning_metrics: _Optional[_Mapping[str, float]] = ...) -> None: ...

class CacheStatusTransition(_message.Message):
    __slots__ = ("from_status", "to_status", "timestamp", "reason", "triggered_by", "context")
    class ContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    FROM_STATUS_FIELD_NUMBER: _ClassVar[int]
    TO_STATUS_FIELD_NUMBER: _ClassVar[int]
    TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    TRIGGERED_BY_FIELD_NUMBER: _ClassVar[int]
    CONTEXT_FIELD_NUMBER: _ClassVar[int]
    from_status: CacheStatus
    to_status: CacheStatus
    timestamp: _timestamp_pb2.Timestamp
    reason: str
    triggered_by: str
    context: _containers.ScalarMap[str, str]
    def __init__(self, from_status: _Optional[_Union[CacheStatus, str]] = ..., to_status: _Optional[_Union[CacheStatus, str]] = ..., timestamp: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., reason: _Optional[str] = ..., triggered_by: _Optional[str] = ..., context: _Optional[_Mapping[str, str]] = ...) -> None: ...

class PutCacheEntryRequest(_message.Message):
    __slots__ = ("key", "value", "value_type", "type", "category", "tags", "expires_at", "ttl_seconds", "auto_extend_ttl", "priority", "eviction_policy", "pin_entry", "compress_data", "validate_data", "checksum", "version", "depends_on", "parent_entry_id", "metadata", "source_service", "session_id", "user_id", "overwrite_existing", "return_existing", "async_operation", "timeout_seconds")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    KEY_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    VALUE_TYPE_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AT_FIELD_NUMBER: _ClassVar[int]
    TTL_SECONDS_FIELD_NUMBER: _ClassVar[int]
    AUTO_EXTEND_TTL_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    EVICTION_POLICY_FIELD_NUMBER: _ClassVar[int]
    PIN_ENTRY_FIELD_NUMBER: _ClassVar[int]
    COMPRESS_DATA_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_DATA_FIELD_NUMBER: _ClassVar[int]
    CHECKSUM_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    DEPENDS_ON_FIELD_NUMBER: _ClassVar[int]
    PARENT_ENTRY_ID_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    OVERWRITE_EXISTING_FIELD_NUMBER: _ClassVar[int]
    RETURN_EXISTING_FIELD_NUMBER: _ClassVar[int]
    ASYNC_OPERATION_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    key: str
    value: bytes
    value_type: str
    type: CacheType
    category: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    expires_at: _timestamp_pb2.Timestamp
    ttl_seconds: int
    auto_extend_ttl: bool
    priority: CachePriority
    eviction_policy: EvictionPolicy
    pin_entry: bool
    compress_data: bool
    validate_data: bool
    checksum: str
    version: str
    depends_on: _containers.RepeatedScalarFieldContainer[str]
    parent_entry_id: str
    metadata: _containers.ScalarMap[str, str]
    source_service: str
    session_id: str
    user_id: str
    overwrite_existing: bool
    return_existing: bool
    async_operation: bool
    timeout_seconds: int
    def __init__(self, key: _Optional[str] = ..., value: _Optional[bytes] = ..., value_type: _Optional[str] = ..., type: _Optional[_Union[CacheType, str]] = ..., category: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., expires_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., ttl_seconds: _Optional[int] = ..., auto_extend_ttl: bool = ..., priority: _Optional[_Union[CachePriority, str]] = ..., eviction_policy: _Optional[_Union[EvictionPolicy, str]] = ..., pin_entry: bool = ..., compress_data: bool = ..., validate_data: bool = ..., checksum: _Optional[str] = ..., version: _Optional[str] = ..., depends_on: _Optional[_Iterable[str]] = ..., parent_entry_id: _Optional[str] = ..., metadata: _Optional[_Mapping[str, str]] = ..., source_service: _Optional[str] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., overwrite_existing: bool = ..., return_existing: bool = ..., async_operation: bool = ..., timeout_seconds: _Optional[int] = ...) -> None: ...

class PutCacheEntryResponse(_message.Message):
    __slots__ = ("entry_id", "success", "message", "warnings", "entry", "was_existing", "was_overwritten", "operation_time_ms", "performance_metrics", "value_size_bytes", "is_compressed", "compression_ratio", "validation_passed", "validation_message", "stored_checksum")
    class PerformanceMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    ENTRY_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    ENTRY_FIELD_NUMBER: _ClassVar[int]
    WAS_EXISTING_FIELD_NUMBER: _ClassVar[int]
    WAS_OVERWRITTEN_FIELD_NUMBER: _ClassVar[int]
    OPERATION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    VALUE_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    IS_COMPRESSED_FIELD_NUMBER: _ClassVar[int]
    COMPRESSION_RATIO_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_PASSED_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    STORED_CHECKSUM_FIELD_NUMBER: _ClassVar[int]
    entry_id: str
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    entry: CacheEntry
    was_existing: bool
    was_overwritten: bool
    operation_time_ms: float
    performance_metrics: _containers.ScalarMap[str, float]
    value_size_bytes: int
    is_compressed: bool
    compression_ratio: float
    validation_passed: bool
    validation_message: str
    stored_checksum: str
    def __init__(self, entry_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., entry: _Optional[_Union[CacheEntry, _Mapping]] = ..., was_existing: bool = ..., was_overwritten: bool = ..., operation_time_ms: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., value_size_bytes: _Optional[int] = ..., is_compressed: bool = ..., compression_ratio: _Optional[float] = ..., validation_passed: bool = ..., validation_message: _Optional[str] = ..., stored_checksum: _Optional[str] = ...) -> None: ...

class GetCacheEntryRequest(_message.Message):
    __slots__ = ("key", "include_metadata", "include_access_stats", "update_access_time", "extend_ttl_on_access", "ttl_extension_seconds", "validate_data", "decompress_data", "timeout_seconds")
    KEY_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_METADATA_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ACCESS_STATS_FIELD_NUMBER: _ClassVar[int]
    UPDATE_ACCESS_TIME_FIELD_NUMBER: _ClassVar[int]
    EXTEND_TTL_ON_ACCESS_FIELD_NUMBER: _ClassVar[int]
    TTL_EXTENSION_SECONDS_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_DATA_FIELD_NUMBER: _ClassVar[int]
    DECOMPRESS_DATA_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    key: str
    include_metadata: bool
    include_access_stats: bool
    update_access_time: bool
    extend_ttl_on_access: bool
    ttl_extension_seconds: int
    validate_data: bool
    decompress_data: bool
    timeout_seconds: int
    def __init__(self, key: _Optional[str] = ..., include_metadata: bool = ..., include_access_stats: bool = ..., update_access_time: bool = ..., extend_ttl_on_access: bool = ..., ttl_extension_seconds: _Optional[int] = ..., validate_data: bool = ..., decompress_data: bool = ..., timeout_seconds: _Optional[int] = ...) -> None: ...

class GetCacheEntryResponse(_message.Message):
    __slots__ = ("entry", "success", "message", "from_cache", "access_time", "access_count", "operation_time_ms", "performance_metrics", "validation_passed", "validation_message", "retrieved_checksum", "warnings", "is_expired", "near_expiration")
    class PerformanceMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    ENTRY_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    FROM_CACHE_FIELD_NUMBER: _ClassVar[int]
    ACCESS_TIME_FIELD_NUMBER: _ClassVar[int]
    ACCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    OPERATION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_PASSED_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RETRIEVED_CHECKSUM_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    IS_EXPIRED_FIELD_NUMBER: _ClassVar[int]
    NEAR_EXPIRATION_FIELD_NUMBER: _ClassVar[int]
    entry: CacheEntry
    success: bool
    message: str
    from_cache: bool
    access_time: _timestamp_pb2.Timestamp
    access_count: int
    operation_time_ms: float
    performance_metrics: _containers.ScalarMap[str, float]
    validation_passed: bool
    validation_message: str
    retrieved_checksum: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    is_expired: bool
    near_expiration: bool
    def __init__(self, entry: _Optional[_Union[CacheEntry, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ..., from_cache: bool = ..., access_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., access_count: _Optional[int] = ..., operation_time_ms: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., validation_passed: bool = ..., validation_message: _Optional[str] = ..., retrieved_checksum: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., is_expired: bool = ..., near_expiration: bool = ...) -> None: ...

class BatchGetCacheEntryRequest(_message.Message):
    __slots__ = ("keys", "include_metadata", "include_access_stats", "update_access_times", "fail_fast", "max_concurrent", "batch_timeout_seconds")
    KEYS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_METADATA_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ACCESS_STATS_FIELD_NUMBER: _ClassVar[int]
    UPDATE_ACCESS_TIMES_FIELD_NUMBER: _ClassVar[int]
    FAIL_FAST_FIELD_NUMBER: _ClassVar[int]
    MAX_CONCURRENT_FIELD_NUMBER: _ClassVar[int]
    BATCH_TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    keys: _containers.RepeatedScalarFieldContainer[str]
    include_metadata: bool
    include_access_stats: bool
    update_access_times: bool
    fail_fast: bool
    max_concurrent: int
    batch_timeout_seconds: int
    def __init__(self, keys: _Optional[_Iterable[str]] = ..., include_metadata: bool = ..., include_access_stats: bool = ..., update_access_times: bool = ..., fail_fast: bool = ..., max_concurrent: _Optional[int] = ..., batch_timeout_seconds: _Optional[int] = ...) -> None: ...

class BatchGetCacheEntryResponse(_message.Message):
    __slots__ = ("results", "success_count", "failure_count", "cache_hit_count", "cache_miss_count", "total_operation_time_ms", "success", "message")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    FAILURE_COUNT_FIELD_NUMBER: _ClassVar[int]
    CACHE_HIT_COUNT_FIELD_NUMBER: _ClassVar[int]
    CACHE_MISS_COUNT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_OPERATION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[BatchGetResult]
    success_count: int
    failure_count: int
    cache_hit_count: int
    cache_miss_count: int
    total_operation_time_ms: float
    success: bool
    message: str
    def __init__(self, results: _Optional[_Iterable[_Union[BatchGetResult, _Mapping]]] = ..., success_count: _Optional[int] = ..., failure_count: _Optional[int] = ..., cache_hit_count: _Optional[int] = ..., cache_miss_count: _Optional[int] = ..., total_operation_time_ms: _Optional[float] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class BatchGetResult(_message.Message):
    __slots__ = ("key", "success", "message", "entry", "from_cache", "operation_time_ms")
    KEY_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    ENTRY_FIELD_NUMBER: _ClassVar[int]
    FROM_CACHE_FIELD_NUMBER: _ClassVar[int]
    OPERATION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    key: str
    success: bool
    message: str
    entry: CacheEntry
    from_cache: bool
    operation_time_ms: float
    def __init__(self, key: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., entry: _Optional[_Union[CacheEntry, _Mapping]] = ..., from_cache: bool = ..., operation_time_ms: _Optional[float] = ...) -> None: ...

class DeleteCacheEntryRequest(_message.Message):
    __slots__ = ("key", "soft_delete", "reason", "delete_dependents", "notify_dependencies", "validate_before_delete", "timeout_seconds")
    KEY_FIELD_NUMBER: _ClassVar[int]
    SOFT_DELETE_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    DELETE_DEPENDENTS_FIELD_NUMBER: _ClassVar[int]
    NOTIFY_DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_BEFORE_DELETE_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    key: str
    soft_delete: bool
    reason: str
    delete_dependents: bool
    notify_dependencies: bool
    validate_before_delete: bool
    timeout_seconds: int
    def __init__(self, key: _Optional[str] = ..., soft_delete: bool = ..., reason: _Optional[str] = ..., delete_dependents: bool = ..., notify_dependencies: bool = ..., validate_before_delete: bool = ..., timeout_seconds: _Optional[int] = ...) -> None: ...

class DeleteCacheEntryResponse(_message.Message):
    __slots__ = ("success", "message", "deleted_entry_ids", "deleted_count", "affected_dependents", "operation_time_ms", "performance_metrics", "validation_passed", "validation_message")
    class PerformanceMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    DELETED_ENTRY_IDS_FIELD_NUMBER: _ClassVar[int]
    DELETED_COUNT_FIELD_NUMBER: _ClassVar[int]
    AFFECTED_DEPENDENTS_FIELD_NUMBER: _ClassVar[int]
    OPERATION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_PASSED_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    success: bool
    message: str
    deleted_entry_ids: _containers.RepeatedScalarFieldContainer[str]
    deleted_count: int
    affected_dependents: _containers.RepeatedScalarFieldContainer[str]
    operation_time_ms: float
    performance_metrics: _containers.ScalarMap[str, float]
    validation_passed: bool
    validation_message: str
    def __init__(self, success: bool = ..., message: _Optional[str] = ..., deleted_entry_ids: _Optional[_Iterable[str]] = ..., deleted_count: _Optional[int] = ..., affected_dependents: _Optional[_Iterable[str]] = ..., operation_time_ms: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., validation_passed: bool = ..., validation_message: _Optional[str] = ...) -> None: ...

class ListCacheEntriesRequest(_message.Message):
    __slots__ = ("type_filter", "category_filter", "tag_filter", "status_filter", "source_service_filter", "session_id_filter", "user_id_filter", "created_after", "created_before", "expires_after", "expires_before", "last_accessed_after", "min_access_count", "max_access_count", "min_hit_rate", "max_hit_rate", "min_size_bytes", "max_size_bytes", "priority_filter", "pinned_only", "warm_only", "text_search", "key_pattern", "limit", "offset", "sort_by", "sort_descending")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FILTER_FIELD_NUMBER: _ClassVar[int]
    TAG_FILTER_FIELD_NUMBER: _ClassVar[int]
    STATUS_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_AFTER_FIELD_NUMBER: _ClassVar[int]
    EXPIRES_BEFORE_FIELD_NUMBER: _ClassVar[int]
    LAST_ACCESSED_AFTER_FIELD_NUMBER: _ClassVar[int]
    MIN_ACCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    MAX_ACCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    MIN_HIT_RATE_FIELD_NUMBER: _ClassVar[int]
    MAX_HIT_RATE_FIELD_NUMBER: _ClassVar[int]
    MIN_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    MAX_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FILTER_FIELD_NUMBER: _ClassVar[int]
    PINNED_ONLY_FIELD_NUMBER: _ClassVar[int]
    WARM_ONLY_FIELD_NUMBER: _ClassVar[int]
    TEXT_SEARCH_FIELD_NUMBER: _ClassVar[int]
    KEY_PATTERN_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    SORT_BY_FIELD_NUMBER: _ClassVar[int]
    SORT_DESCENDING_FIELD_NUMBER: _ClassVar[int]
    type_filter: CacheType
    category_filter: str
    tag_filter: _containers.RepeatedScalarFieldContainer[str]
    status_filter: CacheStatus
    source_service_filter: str
    session_id_filter: str
    user_id_filter: str
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    expires_after: _timestamp_pb2.Timestamp
    expires_before: _timestamp_pb2.Timestamp
    last_accessed_after: _timestamp_pb2.Timestamp
    min_access_count: int
    max_access_count: int
    min_hit_rate: float
    max_hit_rate: float
    min_size_bytes: int
    max_size_bytes: int
    priority_filter: _containers.RepeatedScalarFieldContainer[CachePriority]
    pinned_only: bool
    warm_only: bool
    text_search: str
    key_pattern: str
    limit: int
    offset: int
    sort_by: str
    sort_descending: bool
    def __init__(self, type_filter: _Optional[_Union[CacheType, str]] = ..., category_filter: _Optional[str] = ..., tag_filter: _Optional[_Iterable[str]] = ..., status_filter: _Optional[_Union[CacheStatus, str]] = ..., source_service_filter: _Optional[str] = ..., session_id_filter: _Optional[str] = ..., user_id_filter: _Optional[str] = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., expires_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., expires_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., last_accessed_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., min_access_count: _Optional[int] = ..., max_access_count: _Optional[int] = ..., min_hit_rate: _Optional[float] = ..., max_hit_rate: _Optional[float] = ..., min_size_bytes: _Optional[int] = ..., max_size_bytes: _Optional[int] = ..., priority_filter: _Optional[_Iterable[_Union[CachePriority, str]]] = ..., pinned_only: bool = ..., warm_only: bool = ..., text_search: _Optional[str] = ..., key_pattern: _Optional[str] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ..., sort_by: _Optional[str] = ..., sort_descending: bool = ...) -> None: ...

class ListCacheEntriesResponse(_message.Message):
    __slots__ = ("entries", "total_count", "success", "message", "returned_count", "next_offset", "has_more", "type_counts", "category_counts", "status_counts", "total_size_bytes", "average_hit_rate")
    class TypeCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class CategoryCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class StatusCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    ENTRIES_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RETURNED_COUNT_FIELD_NUMBER: _ClassVar[int]
    NEXT_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    TYPE_COUNTS_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_COUNTS_FIELD_NUMBER: _ClassVar[int]
    STATUS_COUNTS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_HIT_RATE_FIELD_NUMBER: _ClassVar[int]
    entries: _containers.RepeatedCompositeFieldContainer[CacheEntry]
    total_count: int
    success: bool
    message: str
    returned_count: int
    next_offset: int
    has_more: bool
    type_counts: _containers.ScalarMap[str, int]
    category_counts: _containers.ScalarMap[str, int]
    status_counts: _containers.ScalarMap[str, int]
    total_size_bytes: int
    average_hit_rate: float
    def __init__(self, entries: _Optional[_Iterable[_Union[CacheEntry, _Mapping]]] = ..., total_count: _Optional[int] = ..., success: bool = ..., message: _Optional[str] = ..., returned_count: _Optional[int] = ..., next_offset: _Optional[int] = ..., has_more: bool = ..., type_counts: _Optional[_Mapping[str, int]] = ..., category_counts: _Optional[_Mapping[str, int]] = ..., status_counts: _Optional[_Mapping[str, int]] = ..., total_size_bytes: _Optional[int] = ..., average_hit_rate: _Optional[float] = ...) -> None: ...

class WarmCacheRequest(_message.Message):
    __slots__ = ("keys", "type_filter", "category_filter", "tags", "strategy", "max_concurrent", "batch_size", "priority_threshold", "use_access_patterns", "use_ml_prediction", "confidence_threshold", "validate_warmed_data", "timeout_seconds", "warming_context")
    class WarmingContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    KEYS_FIELD_NUMBER: _ClassVar[int]
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FILTER_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    MAX_CONCURRENT_FIELD_NUMBER: _ClassVar[int]
    BATCH_SIZE_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    USE_ACCESS_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    USE_ML_PREDICTION_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_WARMED_DATA_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    WARMING_CONTEXT_FIELD_NUMBER: _ClassVar[int]
    keys: _containers.RepeatedScalarFieldContainer[str]
    type_filter: CacheType
    category_filter: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    strategy: WarmingStrategy
    max_concurrent: int
    batch_size: int
    priority_threshold: float
    use_access_patterns: bool
    use_ml_prediction: bool
    confidence_threshold: float
    validate_warmed_data: bool
    timeout_seconds: int
    warming_context: _containers.ScalarMap[str, str]
    def __init__(self, keys: _Optional[_Iterable[str]] = ..., type_filter: _Optional[_Union[CacheType, str]] = ..., category_filter: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., strategy: _Optional[_Union[WarmingStrategy, str]] = ..., max_concurrent: _Optional[int] = ..., batch_size: _Optional[int] = ..., priority_threshold: _Optional[float] = ..., use_access_patterns: bool = ..., use_ml_prediction: bool = ..., confidence_threshold: _Optional[float] = ..., validate_warmed_data: bool = ..., timeout_seconds: _Optional[int] = ..., warming_context: _Optional[_Mapping[str, str]] = ...) -> None: ...

class WarmCacheResponse(_message.Message):
    __slots__ = ("success", "message", "warmed_keys", "failed_keys", "failure_reasons", "total_warming_time_ms", "performance_metrics", "entries_warmed", "average_warming_time_ms", "prediction_accuracy", "prediction_insights")
    class FailureReasonsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class PerformanceMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARMED_KEYS_FIELD_NUMBER: _ClassVar[int]
    FAILED_KEYS_FIELD_NUMBER: _ClassVar[int]
    FAILURE_REASONS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_WARMING_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_WARMED_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_WARMING_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PREDICTION_ACCURACY_FIELD_NUMBER: _ClassVar[int]
    PREDICTION_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    success: bool
    message: str
    warmed_keys: _containers.RepeatedScalarFieldContainer[str]
    failed_keys: _containers.RepeatedScalarFieldContainer[str]
    failure_reasons: _containers.ScalarMap[str, str]
    total_warming_time_ms: float
    performance_metrics: _containers.ScalarMap[str, float]
    entries_warmed: int
    average_warming_time_ms: float
    prediction_accuracy: float
    prediction_insights: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, success: bool = ..., message: _Optional[str] = ..., warmed_keys: _Optional[_Iterable[str]] = ..., failed_keys: _Optional[_Iterable[str]] = ..., failure_reasons: _Optional[_Mapping[str, str]] = ..., total_warming_time_ms: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., entries_warmed: _Optional[int] = ..., average_warming_time_ms: _Optional[float] = ..., prediction_accuracy: _Optional[float] = ..., prediction_insights: _Optional[_Iterable[str]] = ...) -> None: ...

class GetCacheStatisticsRequest(_message.Message):
    __slots__ = ("type_filter", "category_filter", "source_service_filter", "start_time", "end_time", "include_access_patterns", "include_performance_metrics", "include_size_analysis", "include_temporal_trends", "include_hit_rate_analysis", "include_eviction_analysis")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ACCESS_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SIZE_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TEMPORAL_TRENDS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_HIT_RATE_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_EVICTION_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    type_filter: CacheType
    category_filter: str
    source_service_filter: str
    start_time: _timestamp_pb2.Timestamp
    end_time: _timestamp_pb2.Timestamp
    include_access_patterns: bool
    include_performance_metrics: bool
    include_size_analysis: bool
    include_temporal_trends: bool
    include_hit_rate_analysis: bool
    include_eviction_analysis: bool
    def __init__(self, type_filter: _Optional[_Union[CacheType, str]] = ..., category_filter: _Optional[str] = ..., source_service_filter: _Optional[str] = ..., start_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., include_access_patterns: bool = ..., include_performance_metrics: bool = ..., include_size_analysis: bool = ..., include_temporal_trends: bool = ..., include_hit_rate_analysis: bool = ..., include_eviction_analysis: bool = ...) -> None: ...

class GetCacheStatisticsResponse(_message.Message):
    __slots__ = ("statistics", "success", "message")
    STATISTICS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    statistics: CacheStatistics
    success: bool
    message: str
    def __init__(self, statistics: _Optional[_Union[CacheStatistics, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class CacheStatistics(_message.Message):
    __slots__ = ("total_entries", "entries_by_type", "entries_by_category", "entries_by_status", "entries_by_priority", "total_size_bytes", "average_entry_size_bytes", "largest_entry_size_bytes", "smallest_entry_size_bytes", "size_distribution", "total_accesses", "overall_hit_rate", "hit_rate_by_type", "hit_rate_by_category", "accesses_by_hour", "accesses_by_day", "average_access_time_ms", "median_access_time_ms", "p95_access_time_ms", "p99_access_time_ms", "access_time_by_type", "total_evictions", "evictions_by_reason", "evictions_by_type", "average_entry_age_seconds", "evictions_by_policy", "entries_over_time", "hit_rate_over_time", "size_over_time", "access_time_over_time", "hot_entries", "cold_entries", "access_frequency_distribution", "compressed_entries", "average_compression_ratio", "total_compressed_size_bytes", "total_uncompressed_size_bytes", "space_savings_ratio", "prediction_accuracy", "learned_patterns", "learning_metrics", "optimization_suggestions")
    class EntriesByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class EntriesByCategoryEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class EntriesByStatusEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class EntriesByPriorityEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class SizeDistributionEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class HitRateByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class HitRateByCategoryEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class AccessesByHourEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class AccessesByDayEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class AccessTimeByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class EvictionsByReasonEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class EvictionsByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class EvictionsByPolicyEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: int
        value: int
        def __init__(self, key: _Optional[int] = ..., value: _Optional[int] = ...) -> None: ...
    class EntriesOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class HitRateOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class SizeOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class AccessTimeOverTimeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class AccessFrequencyDistributionEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class LearningMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    TOTAL_ENTRIES_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_BY_CATEGORY_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_BY_STATUS_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_BY_PRIORITY_FIELD_NUMBER: _ClassVar[int]
    TOTAL_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_ENTRY_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    LARGEST_ENTRY_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    SMALLEST_ENTRY_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    SIZE_DISTRIBUTION_FIELD_NUMBER: _ClassVar[int]
    TOTAL_ACCESSES_FIELD_NUMBER: _ClassVar[int]
    OVERALL_HIT_RATE_FIELD_NUMBER: _ClassVar[int]
    HIT_RATE_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    HIT_RATE_BY_CATEGORY_FIELD_NUMBER: _ClassVar[int]
    ACCESSES_BY_HOUR_FIELD_NUMBER: _ClassVar[int]
    ACCESSES_BY_DAY_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_ACCESS_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEDIAN_ACCESS_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P95_ACCESS_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P99_ACCESS_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    ACCESS_TIME_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_EVICTIONS_FIELD_NUMBER: _ClassVar[int]
    EVICTIONS_BY_REASON_FIELD_NUMBER: _ClassVar[int]
    EVICTIONS_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_ENTRY_AGE_SECONDS_FIELD_NUMBER: _ClassVar[int]
    EVICTIONS_BY_POLICY_FIELD_NUMBER: _ClassVar[int]
    ENTRIES_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    HIT_RATE_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    SIZE_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    ACCESS_TIME_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    HOT_ENTRIES_FIELD_NUMBER: _ClassVar[int]
    COLD_ENTRIES_FIELD_NUMBER: _ClassVar[int]
    ACCESS_FREQUENCY_DISTRIBUTION_FIELD_NUMBER: _ClassVar[int]
    COMPRESSED_ENTRIES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_COMPRESSION_RATIO_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COMPRESSED_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    TOTAL_UNCOMPRESSED_SIZE_BYTES_FIELD_NUMBER: _ClassVar[int]
    SPACE_SAVINGS_RATIO_FIELD_NUMBER: _ClassVar[int]
    PREDICTION_ACCURACY_FIELD_NUMBER: _ClassVar[int]
    LEARNED_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    LEARNING_METRICS_FIELD_NUMBER: _ClassVar[int]
    OPTIMIZATION_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    total_entries: int
    entries_by_type: _containers.ScalarMap[str, int]
    entries_by_category: _containers.ScalarMap[str, int]
    entries_by_status: _containers.ScalarMap[str, int]
    entries_by_priority: _containers.ScalarMap[str, int]
    total_size_bytes: int
    average_entry_size_bytes: float
    largest_entry_size_bytes: int
    smallest_entry_size_bytes: int
    size_distribution: _containers.ScalarMap[str, int]
    total_accesses: int
    overall_hit_rate: float
    hit_rate_by_type: _containers.ScalarMap[str, float]
    hit_rate_by_category: _containers.ScalarMap[str, float]
    accesses_by_hour: _containers.ScalarMap[str, int]
    accesses_by_day: _containers.ScalarMap[str, int]
    average_access_time_ms: float
    median_access_time_ms: float
    p95_access_time_ms: float
    p99_access_time_ms: float
    access_time_by_type: _containers.ScalarMap[str, float]
    total_evictions: int
    evictions_by_reason: _containers.ScalarMap[str, int]
    evictions_by_type: _containers.ScalarMap[str, int]
    average_entry_age_seconds: float
    evictions_by_policy: _containers.ScalarMap[int, int]
    entries_over_time: _containers.ScalarMap[str, int]
    hit_rate_over_time: _containers.ScalarMap[str, float]
    size_over_time: _containers.ScalarMap[str, int]
    access_time_over_time: _containers.ScalarMap[str, float]
    hot_entries: _containers.RepeatedScalarFieldContainer[str]
    cold_entries: _containers.RepeatedScalarFieldContainer[str]
    access_frequency_distribution: _containers.ScalarMap[str, float]
    compressed_entries: int
    average_compression_ratio: float
    total_compressed_size_bytes: int
    total_uncompressed_size_bytes: int
    space_savings_ratio: float
    prediction_accuracy: float
    learned_patterns: _containers.RepeatedScalarFieldContainer[str]
    learning_metrics: _containers.ScalarMap[str, float]
    optimization_suggestions: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, total_entries: _Optional[int] = ..., entries_by_type: _Optional[_Mapping[str, int]] = ..., entries_by_category: _Optional[_Mapping[str, int]] = ..., entries_by_status: _Optional[_Mapping[str, int]] = ..., entries_by_priority: _Optional[_Mapping[str, int]] = ..., total_size_bytes: _Optional[int] = ..., average_entry_size_bytes: _Optional[float] = ..., largest_entry_size_bytes: _Optional[int] = ..., smallest_entry_size_bytes: _Optional[int] = ..., size_distribution: _Optional[_Mapping[str, int]] = ..., total_accesses: _Optional[int] = ..., overall_hit_rate: _Optional[float] = ..., hit_rate_by_type: _Optional[_Mapping[str, float]] = ..., hit_rate_by_category: _Optional[_Mapping[str, float]] = ..., accesses_by_hour: _Optional[_Mapping[str, int]] = ..., accesses_by_day: _Optional[_Mapping[str, int]] = ..., average_access_time_ms: _Optional[float] = ..., median_access_time_ms: _Optional[float] = ..., p95_access_time_ms: _Optional[float] = ..., p99_access_time_ms: _Optional[float] = ..., access_time_by_type: _Optional[_Mapping[str, float]] = ..., total_evictions: _Optional[int] = ..., evictions_by_reason: _Optional[_Mapping[str, int]] = ..., evictions_by_type: _Optional[_Mapping[str, int]] = ..., average_entry_age_seconds: _Optional[float] = ..., evictions_by_policy: _Optional[_Mapping[int, int]] = ..., entries_over_time: _Optional[_Mapping[str, int]] = ..., hit_rate_over_time: _Optional[_Mapping[str, float]] = ..., size_over_time: _Optional[_Mapping[str, int]] = ..., access_time_over_time: _Optional[_Mapping[str, float]] = ..., hot_entries: _Optional[_Iterable[str]] = ..., cold_entries: _Optional[_Iterable[str]] = ..., access_frequency_distribution: _Optional[_Mapping[str, float]] = ..., compressed_entries: _Optional[int] = ..., average_compression_ratio: _Optional[float] = ..., total_compressed_size_bytes: _Optional[int] = ..., total_uncompressed_size_bytes: _Optional[int] = ..., space_savings_ratio: _Optional[float] = ..., prediction_accuracy: _Optional[float] = ..., learned_patterns: _Optional[_Iterable[str]] = ..., learning_metrics: _Optional[_Mapping[str, float]] = ..., optimization_suggestions: _Optional[_Iterable[str]] = ...) -> None: ...
