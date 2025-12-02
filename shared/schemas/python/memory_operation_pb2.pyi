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

class OperationType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    OPERATION_TYPE_UNSPECIFIED: _ClassVar[OperationType]
    OPERATION_TYPE_RETRIEVE_EPISODES: _ClassVar[OperationType]
    OPERATION_TYPE_RETRIEVE_PRINCIPLES: _ClassVar[OperationType]
    OPERATION_TYPE_RETRIEVE_WORKING_STATE: _ClassVar[OperationType]
    OPERATION_TYPE_STORE_EPISODE: _ClassVar[OperationType]
    OPERATION_TYPE_STORE_PRINCIPLE: _ClassVar[OperationType]
    OPERATION_TYPE_UPDATE_WORKING_STATE: _ClassVar[OperationType]
    OPERATION_TYPE_CONSOLIDATE_EPISODES: _ClassVar[OperationType]
    OPERATION_TYPE_CLUSTER_EPISODES: _ClassVar[OperationType]
    OPERATION_TYPE_SYNTHESIZE_PRINCIPLE: _ClassVar[OperationType]
    OPERATION_TYPE_CACHE_PUT: _ClassVar[OperationType]
    OPERATION_TYPE_CACHE_GET: _ClassVar[OperationType]
    OPERATION_TYPE_CACHE_INVALIDATE: _ClassVar[OperationType]
    OPERATION_TYPE_CACHE_WARM: _ClassVar[OperationType]
    OPERATION_TYPE_INDEX_CREATE: _ClassVar[OperationType]
    OPERATION_TYPE_INDEX_UPDATE: _ClassVar[OperationType]
    OPERATION_TYPE_INDEX_REBUILD: _ClassVar[OperationType]
    OPERATION_TYPE_CLEANUP_EXPIRED: _ClassVar[OperationType]
    OPERATION_TYPE_COMPACT_STORAGE: _ClassVar[OperationType]
    OPERATION_TYPE_BACKUP_DATA: _ClassVar[OperationType]
    OPERATION_TYPE_RESTORE_DATA: _ClassVar[OperationType]
    OPERATION_TYPE_UPDATE_POLICY: _ClassVar[OperationType]
    OPERATION_TYPE_COLLECT_REWARD: _ClassVar[OperationType]
    OPERATION_TYPE_TRAIN_MODEL: _ClassVar[OperationType]
    OPERATION_TYPE_EVALUATE_POLICY: _ClassVar[OperationType]

class OperationStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    OPERATION_STATUS_UNSPECIFIED: _ClassVar[OperationStatus]
    OPERATION_STATUS_PENDING: _ClassVar[OperationStatus]
    OPERATION_STATUS_RUNNING: _ClassVar[OperationStatus]
    OPERATION_STATUS_COMPLETED: _ClassVar[OperationStatus]
    OPERATION_STATUS_FAILED: _ClassVar[OperationStatus]
    OPERATION_STATUS_CANCELLED: _ClassVar[OperationStatus]
    OPERATION_STATUS_RETRYING: _ClassVar[OperationStatus]
    OPERATION_STATUS_BLOCKED: _ClassVar[OperationStatus]
OPERATION_TYPE_UNSPECIFIED: OperationType
OPERATION_TYPE_RETRIEVE_EPISODES: OperationType
OPERATION_TYPE_RETRIEVE_PRINCIPLES: OperationType
OPERATION_TYPE_RETRIEVE_WORKING_STATE: OperationType
OPERATION_TYPE_STORE_EPISODE: OperationType
OPERATION_TYPE_STORE_PRINCIPLE: OperationType
OPERATION_TYPE_UPDATE_WORKING_STATE: OperationType
OPERATION_TYPE_CONSOLIDATE_EPISODES: OperationType
OPERATION_TYPE_CLUSTER_EPISODES: OperationType
OPERATION_TYPE_SYNTHESIZE_PRINCIPLE: OperationType
OPERATION_TYPE_CACHE_PUT: OperationType
OPERATION_TYPE_CACHE_GET: OperationType
OPERATION_TYPE_CACHE_INVALIDATE: OperationType
OPERATION_TYPE_CACHE_WARM: OperationType
OPERATION_TYPE_INDEX_CREATE: OperationType
OPERATION_TYPE_INDEX_UPDATE: OperationType
OPERATION_TYPE_INDEX_REBUILD: OperationType
OPERATION_TYPE_CLEANUP_EXPIRED: OperationType
OPERATION_TYPE_COMPACT_STORAGE: OperationType
OPERATION_TYPE_BACKUP_DATA: OperationType
OPERATION_TYPE_RESTORE_DATA: OperationType
OPERATION_TYPE_UPDATE_POLICY: OperationType
OPERATION_TYPE_COLLECT_REWARD: OperationType
OPERATION_TYPE_TRAIN_MODEL: OperationType
OPERATION_TYPE_EVALUATE_POLICY: OperationType
OPERATION_STATUS_UNSPECIFIED: OperationStatus
OPERATION_STATUS_PENDING: OperationStatus
OPERATION_STATUS_RUNNING: OperationStatus
OPERATION_STATUS_COMPLETED: OperationStatus
OPERATION_STATUS_FAILED: OperationStatus
OPERATION_STATUS_CANCELLED: OperationStatus
OPERATION_STATUS_RETRYING: OperationStatus
OPERATION_STATUS_BLOCKED: OperationStatus

class MemoryOperation(_message.Message):
    __slots__ = ("id", "created_at", "executed_at", "completed_at", "type", "status", "source_service", "description", "parameters", "target_ids", "session_id", "user_id", "request_id", "success", "result_message", "results", "warnings", "execution_time_ms", "memory_impacted", "performance_metrics", "error_code", "error_message", "error_details", "error_stack", "retry_count", "max_retries", "next_retry_at", "metadata", "priority", "tags", "depends_on", "blocks")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class ResultsEntry(_message.Message):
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
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    TARGET_IDS_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    RESULT_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEMORY_IMPACTED_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    ERROR_DETAILS_FIELD_NUMBER: _ClassVar[int]
    ERROR_STACK_FIELD_NUMBER: _ClassVar[int]
    RETRY_COUNT_FIELD_NUMBER: _ClassVar[int]
    MAX_RETRIES_FIELD_NUMBER: _ClassVar[int]
    NEXT_RETRY_AT_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    DEPENDS_ON_FIELD_NUMBER: _ClassVar[int]
    BLOCKS_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    executed_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    type: OperationType
    status: OperationStatus
    source_service: str
    description: str
    parameters: _containers.ScalarMap[str, str]
    target_ids: _containers.RepeatedScalarFieldContainer[str]
    session_id: str
    user_id: str
    request_id: str
    success: bool
    result_message: str
    results: _containers.ScalarMap[str, str]
    warnings: _containers.RepeatedScalarFieldContainer[str]
    execution_time_ms: float
    memory_impacted: int
    performance_metrics: _containers.ScalarMap[str, float]
    error_code: str
    error_message: str
    error_details: str
    error_stack: _containers.RepeatedScalarFieldContainer[str]
    retry_count: int
    max_retries: int
    next_retry_at: _timestamp_pb2.Timestamp
    metadata: _containers.ScalarMap[str, str]
    priority: int
    tags: _containers.RepeatedScalarFieldContainer[str]
    depends_on: _containers.RepeatedScalarFieldContainer[str]
    blocks: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., executed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., type: _Optional[_Union[OperationType, str]] = ..., status: _Optional[_Union[OperationStatus, str]] = ..., source_service: _Optional[str] = ..., description: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., target_ids: _Optional[_Iterable[str]] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., request_id: _Optional[str] = ..., success: bool = ..., result_message: _Optional[str] = ..., results: _Optional[_Mapping[str, str]] = ..., warnings: _Optional[_Iterable[str]] = ..., execution_time_ms: _Optional[float] = ..., memory_impacted: _Optional[int] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., error_code: _Optional[str] = ..., error_message: _Optional[str] = ..., error_details: _Optional[str] = ..., error_stack: _Optional[_Iterable[str]] = ..., retry_count: _Optional[int] = ..., max_retries: _Optional[int] = ..., next_retry_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., priority: _Optional[int] = ..., tags: _Optional[_Iterable[str]] = ..., depends_on: _Optional[_Iterable[str]] = ..., blocks: _Optional[_Iterable[str]] = ...) -> None: ...

class ExecuteMemoryOperationRequest(_message.Message):
    __slots__ = ("type", "description", "parameters", "target_ids", "async_execution", "priority", "schedule_at", "timeout_seconds", "session_id", "user_id", "request_id", "depends_on", "wait_for_dependencies", "max_retries", "retry_delay_seconds", "exponential_backoff")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    TYPE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    TARGET_IDS_FIELD_NUMBER: _ClassVar[int]
    ASYNC_EXECUTION_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    SCHEDULE_AT_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    REQUEST_ID_FIELD_NUMBER: _ClassVar[int]
    DEPENDS_ON_FIELD_NUMBER: _ClassVar[int]
    WAIT_FOR_DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    MAX_RETRIES_FIELD_NUMBER: _ClassVar[int]
    RETRY_DELAY_SECONDS_FIELD_NUMBER: _ClassVar[int]
    EXPONENTIAL_BACKOFF_FIELD_NUMBER: _ClassVar[int]
    type: OperationType
    description: str
    parameters: _containers.ScalarMap[str, str]
    target_ids: _containers.RepeatedScalarFieldContainer[str]
    async_execution: bool
    priority: int
    schedule_at: _timestamp_pb2.Timestamp
    timeout_seconds: int
    session_id: str
    user_id: str
    request_id: str
    depends_on: _containers.RepeatedScalarFieldContainer[str]
    wait_for_dependencies: bool
    max_retries: int
    retry_delay_seconds: float
    exponential_backoff: bool
    def __init__(self, type: _Optional[_Union[OperationType, str]] = ..., description: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., target_ids: _Optional[_Iterable[str]] = ..., async_execution: bool = ..., priority: _Optional[int] = ..., schedule_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., timeout_seconds: _Optional[int] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., request_id: _Optional[str] = ..., depends_on: _Optional[_Iterable[str]] = ..., wait_for_dependencies: bool = ..., max_retries: _Optional[int] = ..., retry_delay_seconds: _Optional[float] = ..., exponential_backoff: bool = ...) -> None: ...

class ExecuteMemoryOperationResponse(_message.Message):
    __slots__ = ("operation_id", "success", "message", "status", "results", "warnings", "execution_time_ms", "performance_metrics", "error_code", "error_message", "scheduled_for", "estimated_completion")
    class ResultsEntry(_message.Message):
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
    OPERATION_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    SCHEDULED_FOR_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COMPLETION_FIELD_NUMBER: _ClassVar[int]
    operation_id: str
    success: bool
    message: str
    status: OperationStatus
    results: _containers.ScalarMap[str, str]
    warnings: _containers.RepeatedScalarFieldContainer[str]
    execution_time_ms: float
    performance_metrics: _containers.ScalarMap[str, float]
    error_code: str
    error_message: str
    scheduled_for: _timestamp_pb2.Timestamp
    estimated_completion: _timestamp_pb2.Timestamp
    def __init__(self, operation_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., status: _Optional[_Union[OperationStatus, str]] = ..., results: _Optional[_Mapping[str, str]] = ..., warnings: _Optional[_Iterable[str]] = ..., execution_time_ms: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., error_code: _Optional[str] = ..., error_message: _Optional[str] = ..., scheduled_for: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., estimated_completion: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class GetMemoryOperationRequest(_message.Message):
    __slots__ = ("operation_id", "include_details", "include_dependencies", "include_performance_metrics")
    OPERATION_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_DETAILS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    operation_id: str
    include_details: bool
    include_dependencies: bool
    include_performance_metrics: bool
    def __init__(self, operation_id: _Optional[str] = ..., include_details: bool = ..., include_dependencies: bool = ..., include_performance_metrics: bool = ...) -> None: ...

class GetMemoryOperationResponse(_message.Message):
    __slots__ = ("operation", "dependencies", "blocked_operations", "success", "message")
    OPERATION_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    BLOCKED_OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    operation: MemoryOperation
    dependencies: _containers.RepeatedCompositeFieldContainer[MemoryOperation]
    blocked_operations: _containers.RepeatedCompositeFieldContainer[MemoryOperation]
    success: bool
    message: str
    def __init__(self, operation: _Optional[_Union[MemoryOperation, _Mapping]] = ..., dependencies: _Optional[_Iterable[_Union[MemoryOperation, _Mapping]]] = ..., blocked_operations: _Optional[_Iterable[_Union[MemoryOperation, _Mapping]]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class ListMemoryOperationsRequest(_message.Message):
    __slots__ = ("type_filter", "status_filter", "source_service_filter", "session_id_filter", "user_id_filter", "created_after", "created_before", "executed_after", "executed_before", "success_only", "failed_only", "min_priority", "max_priority", "text_search", "limit", "offset", "sort_by", "sort_descending")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    STATUS_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    EXECUTED_AFTER_FIELD_NUMBER: _ClassVar[int]
    EXECUTED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_ONLY_FIELD_NUMBER: _ClassVar[int]
    FAILED_ONLY_FIELD_NUMBER: _ClassVar[int]
    MIN_PRIORITY_FIELD_NUMBER: _ClassVar[int]
    MAX_PRIORITY_FIELD_NUMBER: _ClassVar[int]
    TEXT_SEARCH_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    SORT_BY_FIELD_NUMBER: _ClassVar[int]
    SORT_DESCENDING_FIELD_NUMBER: _ClassVar[int]
    type_filter: OperationType
    status_filter: OperationStatus
    source_service_filter: str
    session_id_filter: str
    user_id_filter: str
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    executed_after: _timestamp_pb2.Timestamp
    executed_before: _timestamp_pb2.Timestamp
    success_only: bool
    failed_only: bool
    min_priority: int
    max_priority: int
    text_search: str
    limit: int
    offset: int
    sort_by: str
    sort_descending: bool
    def __init__(self, type_filter: _Optional[_Union[OperationType, str]] = ..., status_filter: _Optional[_Union[OperationStatus, str]] = ..., source_service_filter: _Optional[str] = ..., session_id_filter: _Optional[str] = ..., user_id_filter: _Optional[str] = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., executed_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., executed_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., success_only: bool = ..., failed_only: bool = ..., min_priority: _Optional[int] = ..., max_priority: _Optional[int] = ..., text_search: _Optional[str] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ..., sort_by: _Optional[str] = ..., sort_descending: bool = ...) -> None: ...

class ListMemoryOperationsResponse(_message.Message):
    __slots__ = ("operations", "total_count", "success", "message", "returned_count", "next_offset", "has_more")
    OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RETURNED_COUNT_FIELD_NUMBER: _ClassVar[int]
    NEXT_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    operations: _containers.RepeatedCompositeFieldContainer[MemoryOperation]
    total_count: int
    success: bool
    message: str
    returned_count: int
    next_offset: int
    has_more: bool
    def __init__(self, operations: _Optional[_Iterable[_Union[MemoryOperation, _Mapping]]] = ..., total_count: _Optional[int] = ..., success: bool = ..., message: _Optional[str] = ..., returned_count: _Optional[int] = ..., next_offset: _Optional[int] = ..., has_more: bool = ...) -> None: ...

class CancelMemoryOperationRequest(_message.Message):
    __slots__ = ("operation_id", "reason", "force_cancel", "cascade_cancel")
    OPERATION_ID_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    FORCE_CANCEL_FIELD_NUMBER: _ClassVar[int]
    CASCADE_CANCEL_FIELD_NUMBER: _ClassVar[int]
    operation_id: str
    reason: str
    force_cancel: bool
    cascade_cancel: bool
    def __init__(self, operation_id: _Optional[str] = ..., reason: _Optional[str] = ..., force_cancel: bool = ..., cascade_cancel: bool = ...) -> None: ...

class CancelMemoryOperationResponse(_message.Message):
    __slots__ = ("success", "message", "cancelled_operations", "cancelled_count")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    CANCELLED_OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    CANCELLED_COUNT_FIELD_NUMBER: _ClassVar[int]
    success: bool
    message: str
    cancelled_operations: _containers.RepeatedScalarFieldContainer[str]
    cancelled_count: int
    def __init__(self, success: bool = ..., message: _Optional[str] = ..., cancelled_operations: _Optional[_Iterable[str]] = ..., cancelled_count: _Optional[int] = ...) -> None: ...

class RetryMemoryOperationRequest(_message.Message):
    __slots__ = ("operation_id", "reset_retry_count", "override_parameters", "new_max_retries", "new_retry_delay")
    class OverrideParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    OPERATION_ID_FIELD_NUMBER: _ClassVar[int]
    RESET_RETRY_COUNT_FIELD_NUMBER: _ClassVar[int]
    OVERRIDE_PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    NEW_MAX_RETRIES_FIELD_NUMBER: _ClassVar[int]
    NEW_RETRY_DELAY_FIELD_NUMBER: _ClassVar[int]
    operation_id: str
    reset_retry_count: bool
    override_parameters: _containers.ScalarMap[str, str]
    new_max_retries: int
    new_retry_delay: float
    def __init__(self, operation_id: _Optional[str] = ..., reset_retry_count: bool = ..., override_parameters: _Optional[_Mapping[str, str]] = ..., new_max_retries: _Optional[int] = ..., new_retry_delay: _Optional[float] = ...) -> None: ...

class RetryMemoryOperationResponse(_message.Message):
    __slots__ = ("new_operation_id", "success", "message", "scheduled_for")
    NEW_OPERATION_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    SCHEDULED_FOR_FIELD_NUMBER: _ClassVar[int]
    new_operation_id: str
    success: bool
    message: str
    scheduled_for: _timestamp_pb2.Timestamp
    def __init__(self, new_operation_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., scheduled_for: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ...) -> None: ...

class BatchExecuteMemoryOperationsRequest(_message.Message):
    __slots__ = ("operations", "execute_in_parallel", "fail_fast", "max_concurrent", "batch_timeout_seconds")
    OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    EXECUTE_IN_PARALLEL_FIELD_NUMBER: _ClassVar[int]
    FAIL_FAST_FIELD_NUMBER: _ClassVar[int]
    MAX_CONCURRENT_FIELD_NUMBER: _ClassVar[int]
    BATCH_TIMEOUT_SECONDS_FIELD_NUMBER: _ClassVar[int]
    operations: _containers.RepeatedCompositeFieldContainer[ExecuteMemoryOperationRequest]
    execute_in_parallel: bool
    fail_fast: bool
    max_concurrent: int
    batch_timeout_seconds: int
    def __init__(self, operations: _Optional[_Iterable[_Union[ExecuteMemoryOperationRequest, _Mapping]]] = ..., execute_in_parallel: bool = ..., fail_fast: bool = ..., max_concurrent: _Optional[int] = ..., batch_timeout_seconds: _Optional[int] = ...) -> None: ...

class BatchExecuteMemoryOperationsResponse(_message.Message):
    __slots__ = ("results", "success_count", "failure_count", "total_execution_time_ms", "success", "message")
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_COUNT_FIELD_NUMBER: _ClassVar[int]
    FAILURE_COUNT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[BatchOperationResult]
    success_count: int
    failure_count: int
    total_execution_time_ms: float
    success: bool
    message: str
    def __init__(self, results: _Optional[_Iterable[_Union[BatchOperationResult, _Mapping]]] = ..., success_count: _Optional[int] = ..., failure_count: _Optional[int] = ..., total_execution_time_ms: _Optional[float] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class BatchOperationResult(_message.Message):
    __slots__ = ("operation_id", "success", "message", "results", "execution_time_ms")
    class ResultsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    OPERATION_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    operation_id: str
    success: bool
    message: str
    results: _containers.ScalarMap[str, str]
    execution_time_ms: float
    def __init__(self, operation_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., results: _Optional[_Mapping[str, str]] = ..., execution_time_ms: _Optional[float] = ...) -> None: ...

class GetMemoryOperationStatisticsRequest(_message.Message):
    __slots__ = ("type_filter", "source_service_filter", "start_time", "end_time", "include_performance_metrics", "include_success_rates", "include_temporal_trends", "include_error_analysis")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SUCCESS_RATES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TEMPORAL_TRENDS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ERROR_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    type_filter: OperationType
    source_service_filter: str
    start_time: _timestamp_pb2.Timestamp
    end_time: _timestamp_pb2.Timestamp
    include_performance_metrics: bool
    include_success_rates: bool
    include_temporal_trends: bool
    include_error_analysis: bool
    def __init__(self, type_filter: _Optional[_Union[OperationType, str]] = ..., source_service_filter: _Optional[str] = ..., start_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., include_performance_metrics: bool = ..., include_success_rates: bool = ..., include_temporal_trends: bool = ..., include_error_analysis: bool = ...) -> None: ...

class GetMemoryOperationStatisticsResponse(_message.Message):
    __slots__ = ("statistics", "success", "message")
    STATISTICS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    statistics: MemoryOperationStatistics
    success: bool
    message: str
    def __init__(self, statistics: _Optional[_Union[MemoryOperationStatistics, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class MemoryOperationStatistics(_message.Message):
    __slots__ = ("total_operations", "operations_by_type", "operations_by_status", "operations_by_service", "overall_success_rate", "success_rate_by_type", "success_rate_by_service", "average_execution_time_ms", "median_execution_time_ms", "p95_execution_time_ms", "p99_execution_time_ms", "error_counts", "error_rates", "common_errors", "operations_over_time", "success_rate_over_time", "execution_time_over_time", "total_retries", "average_retries_per_operation", "retry_rate_by_type", "operations_by_priority", "average_priority", "operations_with_dependencies", "average_dependencies_per_operation", "dependency_conflicts")
    class OperationsByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class OperationsByStatusEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class OperationsByServiceEntry(_message.Message):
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
    class SuccessRateByServiceEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ErrorCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class ErrorRatesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class OperationsOverTimeEntry(_message.Message):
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
    class RetryRateByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class OperationsByPriorityEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    TOTAL_OPERATIONS_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_BY_STATUS_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_BY_SERVICE_FIELD_NUMBER: _ClassVar[int]
    OVERALL_SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_BY_SERVICE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEDIAN_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P95_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P99_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    ERROR_COUNTS_FIELD_NUMBER: _ClassVar[int]
    ERROR_RATES_FIELD_NUMBER: _ClassVar[int]
    COMMON_ERRORS_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RETRIES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_RETRIES_PER_OPERATION_FIELD_NUMBER: _ClassVar[int]
    RETRY_RATE_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_BY_PRIORITY_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_PRIORITY_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_WITH_DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_DEPENDENCIES_PER_OPERATION_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCY_CONFLICTS_FIELD_NUMBER: _ClassVar[int]
    total_operations: int
    operations_by_type: _containers.ScalarMap[str, int]
    operations_by_status: _containers.ScalarMap[str, int]
    operations_by_service: _containers.ScalarMap[str, int]
    overall_success_rate: float
    success_rate_by_type: _containers.ScalarMap[str, float]
    success_rate_by_service: _containers.ScalarMap[str, float]
    average_execution_time_ms: float
    median_execution_time_ms: float
    p95_execution_time_ms: float
    p99_execution_time_ms: float
    error_counts: _containers.ScalarMap[str, int]
    error_rates: _containers.ScalarMap[str, float]
    common_errors: _containers.RepeatedScalarFieldContainer[str]
    operations_over_time: _containers.ScalarMap[str, int]
    success_rate_over_time: _containers.ScalarMap[str, float]
    execution_time_over_time: _containers.ScalarMap[str, float]
    total_retries: int
    average_retries_per_operation: float
    retry_rate_by_type: _containers.ScalarMap[str, float]
    operations_by_priority: _containers.ScalarMap[str, int]
    average_priority: float
    operations_with_dependencies: int
    average_dependencies_per_operation: float
    dependency_conflicts: int
    def __init__(self, total_operations: _Optional[int] = ..., operations_by_type: _Optional[_Mapping[str, int]] = ..., operations_by_status: _Optional[_Mapping[str, int]] = ..., operations_by_service: _Optional[_Mapping[str, int]] = ..., overall_success_rate: _Optional[float] = ..., success_rate_by_type: _Optional[_Mapping[str, float]] = ..., success_rate_by_service: _Optional[_Mapping[str, float]] = ..., average_execution_time_ms: _Optional[float] = ..., median_execution_time_ms: _Optional[float] = ..., p95_execution_time_ms: _Optional[float] = ..., p99_execution_time_ms: _Optional[float] = ..., error_counts: _Optional[_Mapping[str, int]] = ..., error_rates: _Optional[_Mapping[str, float]] = ..., common_errors: _Optional[_Iterable[str]] = ..., operations_over_time: _Optional[_Mapping[str, int]] = ..., success_rate_over_time: _Optional[_Mapping[str, float]] = ..., execution_time_over_time: _Optional[_Mapping[str, float]] = ..., total_retries: _Optional[int] = ..., average_retries_per_operation: _Optional[float] = ..., retry_rate_by_type: _Optional[_Mapping[str, float]] = ..., operations_by_priority: _Optional[_Mapping[str, int]] = ..., average_priority: _Optional[float] = ..., operations_with_dependencies: _Optional[int] = ..., average_dependencies_per_operation: _Optional[float] = ..., dependency_conflicts: _Optional[int] = ...) -> None: ...
