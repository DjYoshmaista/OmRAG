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

class ExecutionType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    EXECUTION_TYPE_UNSPECIFIED: _ClassVar[ExecutionType]
    EXECUTION_TYPE_PLAN_EXECUTION: _ClassVar[ExecutionType]
    EXECUTION_TYPE_SUBTASK_EXECUTION: _ClassVar[ExecutionType]
    EXECUTION_TYPE_TOOL_EXECUTION: _ClassVar[ExecutionType]
    EXECUTION_TYPE_API_CALL: _ClassVar[ExecutionType]
    EXECUTION_TYPE_FILE_OPERATION: _ClassVar[ExecutionType]
    EXECUTION_TYPE_DATA_PROCESSING: _ClassVar[ExecutionType]
    EXECUTION_TYPE_COMPUTATION: _ClassVar[ExecutionType]
    EXECUTION_TYPE_VALIDATION: _ClassVar[ExecutionType]
    EXECUTION_TYPE_USER_INTERACTION: _ClassVar[ExecutionType]

class ExecutionStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    EXECUTION_STATUS_UNSPECIFIED: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_PENDING: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_RUNNING: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_COMPLETED: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_FAILED: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_CANCELLED: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_TIMEOUT: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_PARTIAL: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_RETRYING: _ClassVar[ExecutionStatus]
    EXECUTION_STATUS_BLOCKED: _ClassVar[ExecutionStatus]
EXECUTION_TYPE_UNSPECIFIED: ExecutionType
EXECUTION_TYPE_PLAN_EXECUTION: ExecutionType
EXECUTION_TYPE_SUBTASK_EXECUTION: ExecutionType
EXECUTION_TYPE_TOOL_EXECUTION: ExecutionType
EXECUTION_TYPE_API_CALL: ExecutionType
EXECUTION_TYPE_FILE_OPERATION: ExecutionType
EXECUTION_TYPE_DATA_PROCESSING: ExecutionType
EXECUTION_TYPE_COMPUTATION: ExecutionType
EXECUTION_TYPE_VALIDATION: ExecutionType
EXECUTION_TYPE_USER_INTERACTION: ExecutionType
EXECUTION_STATUS_UNSPECIFIED: ExecutionStatus
EXECUTION_STATUS_PENDING: ExecutionStatus
EXECUTION_STATUS_RUNNING: ExecutionStatus
EXECUTION_STATUS_COMPLETED: ExecutionStatus
EXECUTION_STATUS_FAILED: ExecutionStatus
EXECUTION_STATUS_CANCELLED: ExecutionStatus
EXECUTION_STATUS_TIMEOUT: ExecutionStatus
EXECUTION_STATUS_PARTIAL: ExecutionStatus
EXECUTION_STATUS_RETRYING: ExecutionStatus
EXECUTION_STATUS_BLOCKED: ExecutionStatus

class ExecutionResult(_message.Message):
    __slots__ = ("id", "created_at", "completed_at", "type", "status", "source_service", "session_id", "user_id", "plan_id", "execution_id", "executed_subtask_ids", "action", "parameters", "inputs", "outputs", "success", "result_message", "results", "artifacts", "warnings", "execution_time_ms", "cpu_time_ms", "memory_usage_mb", "performance_metrics", "quality_score", "accuracy", "completeness", "efficiency", "quality_metrics", "error_code", "error_message", "error_details", "error_stack", "failure_point", "resource_usage", "tools_used", "services_called", "total_cost", "execution_context", "environment_info", "dependencies_used", "configuration", "feedback", "improvement_suggestions", "learning_signals", "metadata", "tags", "priority", "version")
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
    class QualityMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ResourceUsageEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ExecutionContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class EnvironmentInfoEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class ConfigurationEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class LearningSignalsEntry(_message.Message):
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
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_ID_FIELD_NUMBER: _ClassVar[int]
    EXECUTED_SUBTASK_IDS_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    INPUTS_FIELD_NUMBER: _ClassVar[int]
    OUTPUTS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    RESULT_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    CPU_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEMORY_USAGE_MB_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    ACCURACY_FIELD_NUMBER: _ClassVar[int]
    COMPLETENESS_FIELD_NUMBER: _ClassVar[int]
    EFFICIENCY_FIELD_NUMBER: _ClassVar[int]
    QUALITY_METRICS_FIELD_NUMBER: _ClassVar[int]
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    ERROR_DETAILS_FIELD_NUMBER: _ClassVar[int]
    ERROR_STACK_FIELD_NUMBER: _ClassVar[int]
    FAILURE_POINT_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_USAGE_FIELD_NUMBER: _ClassVar[int]
    TOOLS_USED_FIELD_NUMBER: _ClassVar[int]
    SERVICES_CALLED_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COST_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_CONTEXT_FIELD_NUMBER: _ClassVar[int]
    ENVIRONMENT_INFO_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCIES_USED_FIELD_NUMBER: _ClassVar[int]
    CONFIGURATION_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    LEARNING_SIGNALS_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    type: ExecutionType
    status: ExecutionStatus
    source_service: str
    session_id: str
    user_id: str
    plan_id: str
    execution_id: str
    executed_subtask_ids: _containers.RepeatedScalarFieldContainer[str]
    action: str
    parameters: _containers.ScalarMap[str, str]
    inputs: _containers.RepeatedScalarFieldContainer[str]
    outputs: _containers.RepeatedScalarFieldContainer[str]
    success: bool
    result_message: str
    results: _containers.ScalarMap[str, str]
    artifacts: _containers.RepeatedScalarFieldContainer[str]
    warnings: _containers.RepeatedScalarFieldContainer[str]
    execution_time_ms: float
    cpu_time_ms: float
    memory_usage_mb: float
    performance_metrics: _containers.ScalarMap[str, float]
    quality_score: float
    accuracy: float
    completeness: float
    efficiency: float
    quality_metrics: _containers.ScalarMap[str, float]
    error_code: str
    error_message: str
    error_details: str
    error_stack: _containers.RepeatedScalarFieldContainer[str]
    failure_point: str
    resource_usage: _containers.ScalarMap[str, float]
    tools_used: _containers.RepeatedScalarFieldContainer[str]
    services_called: _containers.RepeatedScalarFieldContainer[str]
    total_cost: float
    execution_context: _containers.ScalarMap[str, str]
    environment_info: _containers.ScalarMap[str, str]
    dependencies_used: _containers.RepeatedScalarFieldContainer[str]
    configuration: _containers.ScalarMap[str, str]
    feedback: ExecutionFeedback
    improvement_suggestions: _containers.RepeatedScalarFieldContainer[str]
    learning_signals: _containers.ScalarMap[str, float]
    metadata: _containers.ScalarMap[str, str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    priority: int
    version: str
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., type: _Optional[_Union[ExecutionType, str]] = ..., status: _Optional[_Union[ExecutionStatus, str]] = ..., source_service: _Optional[str] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., plan_id: _Optional[str] = ..., execution_id: _Optional[str] = ..., executed_subtask_ids: _Optional[_Iterable[str]] = ..., action: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., inputs: _Optional[_Iterable[str]] = ..., outputs: _Optional[_Iterable[str]] = ..., success: bool = ..., result_message: _Optional[str] = ..., results: _Optional[_Mapping[str, str]] = ..., artifacts: _Optional[_Iterable[str]] = ..., warnings: _Optional[_Iterable[str]] = ..., execution_time_ms: _Optional[float] = ..., cpu_time_ms: _Optional[float] = ..., memory_usage_mb: _Optional[float] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., quality_score: _Optional[float] = ..., accuracy: _Optional[float] = ..., completeness: _Optional[float] = ..., efficiency: _Optional[float] = ..., quality_metrics: _Optional[_Mapping[str, float]] = ..., error_code: _Optional[str] = ..., error_message: _Optional[str] = ..., error_details: _Optional[str] = ..., error_stack: _Optional[_Iterable[str]] = ..., failure_point: _Optional[str] = ..., resource_usage: _Optional[_Mapping[str, float]] = ..., tools_used: _Optional[_Iterable[str]] = ..., services_called: _Optional[_Iterable[str]] = ..., total_cost: _Optional[float] = ..., execution_context: _Optional[_Mapping[str, str]] = ..., environment_info: _Optional[_Mapping[str, str]] = ..., dependencies_used: _Optional[_Iterable[str]] = ..., configuration: _Optional[_Mapping[str, str]] = ..., feedback: _Optional[_Union[ExecutionFeedback, _Mapping]] = ..., improvement_suggestions: _Optional[_Iterable[str]] = ..., learning_signals: _Optional[_Mapping[str, float]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., tags: _Optional[_Iterable[str]] = ..., priority: _Optional[int] = ..., version: _Optional[str] = ...) -> None: ...

class ExecutionFeedback(_message.Message):
    __slots__ = ("user_satisfaction", "user_comments", "user_issues", "user_suggestions", "system_confidence", "system_warnings", "system_recommendations", "result_accuracy", "result_completeness", "result_relevance", "quality_issues", "performance_rating", "performance_issues", "optimization_suggestions", "learned_patterns", "improvement_areas", "learning_metrics", "context_analysis", "missing_context", "additional_context_needed", "feedback_time", "feedback_source", "feedback_confidence", "feedback_metadata")
    class LearningMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ContextAnalysisEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class FeedbackMetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    USER_SATISFACTION_FIELD_NUMBER: _ClassVar[int]
    USER_COMMENTS_FIELD_NUMBER: _ClassVar[int]
    USER_ISSUES_FIELD_NUMBER: _ClassVar[int]
    USER_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    SYSTEM_CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    SYSTEM_WARNINGS_FIELD_NUMBER: _ClassVar[int]
    SYSTEM_RECOMMENDATIONS_FIELD_NUMBER: _ClassVar[int]
    RESULT_ACCURACY_FIELD_NUMBER: _ClassVar[int]
    RESULT_COMPLETENESS_FIELD_NUMBER: _ClassVar[int]
    RESULT_RELEVANCE_FIELD_NUMBER: _ClassVar[int]
    QUALITY_ISSUES_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_RATING_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_ISSUES_FIELD_NUMBER: _ClassVar[int]
    OPTIMIZATION_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    LEARNED_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_AREAS_FIELD_NUMBER: _ClassVar[int]
    LEARNING_METRICS_FIELD_NUMBER: _ClassVar[int]
    CONTEXT_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    MISSING_CONTEXT_FIELD_NUMBER: _ClassVar[int]
    ADDITIONAL_CONTEXT_NEEDED_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_TIME_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_SOURCE_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_METADATA_FIELD_NUMBER: _ClassVar[int]
    user_satisfaction: float
    user_comments: str
    user_issues: _containers.RepeatedScalarFieldContainer[str]
    user_suggestions: _containers.RepeatedScalarFieldContainer[str]
    system_confidence: float
    system_warnings: _containers.RepeatedScalarFieldContainer[str]
    system_recommendations: _containers.RepeatedScalarFieldContainer[str]
    result_accuracy: float
    result_completeness: float
    result_relevance: float
    quality_issues: _containers.RepeatedScalarFieldContainer[str]
    performance_rating: float
    performance_issues: _containers.RepeatedScalarFieldContainer[str]
    optimization_suggestions: _containers.RepeatedScalarFieldContainer[str]
    learned_patterns: _containers.RepeatedScalarFieldContainer[str]
    improvement_areas: _containers.RepeatedScalarFieldContainer[str]
    learning_metrics: _containers.ScalarMap[str, float]
    context_analysis: _containers.ScalarMap[str, str]
    missing_context: _containers.RepeatedScalarFieldContainer[str]
    additional_context_needed: _containers.RepeatedScalarFieldContainer[str]
    feedback_time: _timestamp_pb2.Timestamp
    feedback_source: str
    feedback_confidence: float
    feedback_metadata: _containers.ScalarMap[str, str]
    def __init__(self, user_satisfaction: _Optional[float] = ..., user_comments: _Optional[str] = ..., user_issues: _Optional[_Iterable[str]] = ..., user_suggestions: _Optional[_Iterable[str]] = ..., system_confidence: _Optional[float] = ..., system_warnings: _Optional[_Iterable[str]] = ..., system_recommendations: _Optional[_Iterable[str]] = ..., result_accuracy: _Optional[float] = ..., result_completeness: _Optional[float] = ..., result_relevance: _Optional[float] = ..., quality_issues: _Optional[_Iterable[str]] = ..., performance_rating: _Optional[float] = ..., performance_issues: _Optional[_Iterable[str]] = ..., optimization_suggestions: _Optional[_Iterable[str]] = ..., learned_patterns: _Optional[_Iterable[str]] = ..., improvement_areas: _Optional[_Iterable[str]] = ..., learning_metrics: _Optional[_Mapping[str, float]] = ..., context_analysis: _Optional[_Mapping[str, str]] = ..., missing_context: _Optional[_Iterable[str]] = ..., additional_context_needed: _Optional[_Iterable[str]] = ..., feedback_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., feedback_source: _Optional[str] = ..., feedback_confidence: _Optional[float] = ..., feedback_metadata: _Optional[_Mapping[str, str]] = ...) -> None: ...

class SubTaskResult(_message.Message):
    __slots__ = ("subtask_id", "subtask_title", "status", "success", "started_at", "completed_at", "duration_ms", "results", "outputs", "artifacts", "performance_metrics", "resource_usage", "error_code", "error_message", "error_details", "dependencies", "dependents", "parallel_execution", "feedback", "improvement_suggestions")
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
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_TITLE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    DURATION_MS_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    OUTPUTS_FIELD_NUMBER: _ClassVar[int]
    ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_USAGE_FIELD_NUMBER: _ClassVar[int]
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    ERROR_DETAILS_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    DEPENDENTS_FIELD_NUMBER: _ClassVar[int]
    PARALLEL_EXECUTION_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    subtask_id: str
    subtask_title: str
    status: ExecutionStatus
    success: bool
    started_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    duration_ms: float
    results: _containers.ScalarMap[str, str]
    outputs: _containers.RepeatedScalarFieldContainer[str]
    artifacts: _containers.RepeatedScalarFieldContainer[str]
    performance_metrics: _containers.ScalarMap[str, float]
    resource_usage: float
    error_code: str
    error_message: str
    error_details: _containers.RepeatedScalarFieldContainer[str]
    dependencies: _containers.RepeatedScalarFieldContainer[str]
    dependents: _containers.RepeatedScalarFieldContainer[str]
    parallel_execution: bool
    feedback: SubTaskFeedback
    improvement_suggestions: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, subtask_id: _Optional[str] = ..., subtask_title: _Optional[str] = ..., status: _Optional[_Union[ExecutionStatus, str]] = ..., success: bool = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., duration_ms: _Optional[float] = ..., results: _Optional[_Mapping[str, str]] = ..., outputs: _Optional[_Iterable[str]] = ..., artifacts: _Optional[_Iterable[str]] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., resource_usage: _Optional[float] = ..., error_code: _Optional[str] = ..., error_message: _Optional[str] = ..., error_details: _Optional[_Iterable[str]] = ..., dependencies: _Optional[_Iterable[str]] = ..., dependents: _Optional[_Iterable[str]] = ..., parallel_execution: bool = ..., feedback: _Optional[_Union[SubTaskFeedback, _Mapping]] = ..., improvement_suggestions: _Optional[_Iterable[str]] = ...) -> None: ...

class SubTaskFeedback(_message.Message):
    __slots__ = ("success_rating", "quality_rating", "efficiency_rating", "feedback", "issues", "improvements", "detailed_ratings")
    class DetailedRatingsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    SUCCESS_RATING_FIELD_NUMBER: _ClassVar[int]
    QUALITY_RATING_FIELD_NUMBER: _ClassVar[int]
    EFFICIENCY_RATING_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    ISSUES_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENTS_FIELD_NUMBER: _ClassVar[int]
    DETAILED_RATINGS_FIELD_NUMBER: _ClassVar[int]
    success_rating: float
    quality_rating: float
    efficiency_rating: float
    feedback: str
    issues: _containers.RepeatedScalarFieldContainer[str]
    improvements: _containers.RepeatedScalarFieldContainer[str]
    detailed_ratings: _containers.ScalarMap[str, float]
    def __init__(self, success_rating: _Optional[float] = ..., quality_rating: _Optional[float] = ..., efficiency_rating: _Optional[float] = ..., feedback: _Optional[str] = ..., issues: _Optional[_Iterable[str]] = ..., improvements: _Optional[_Iterable[str]] = ..., detailed_ratings: _Optional[_Mapping[str, float]] = ...) -> None: ...

class ToolExecution(_message.Message):
    __slots__ = ("tool_name", "tool_version", "tool_action", "inputs", "input_files", "input_parameters", "outputs", "output_files", "artifacts", "execution_time_ms", "memory_usage_mb", "operations_performed", "tool_metrics", "success", "exit_code", "error_message", "warnings", "execution_environment", "dependencies", "configuration_used")
    class InputsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class InputParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class OutputsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class ToolMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ExecutionEnvironmentEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    TOOL_NAME_FIELD_NUMBER: _ClassVar[int]
    TOOL_VERSION_FIELD_NUMBER: _ClassVar[int]
    TOOL_ACTION_FIELD_NUMBER: _ClassVar[int]
    INPUTS_FIELD_NUMBER: _ClassVar[int]
    INPUT_FILES_FIELD_NUMBER: _ClassVar[int]
    INPUT_PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    OUTPUTS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_FILES_FIELD_NUMBER: _ClassVar[int]
    ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEMORY_USAGE_MB_FIELD_NUMBER: _ClassVar[int]
    OPERATIONS_PERFORMED_FIELD_NUMBER: _ClassVar[int]
    TOOL_METRICS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    EXIT_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_ENVIRONMENT_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    CONFIGURATION_USED_FIELD_NUMBER: _ClassVar[int]
    tool_name: str
    tool_version: str
    tool_action: str
    inputs: _containers.ScalarMap[str, str]
    input_files: _containers.RepeatedScalarFieldContainer[str]
    input_parameters: _containers.ScalarMap[str, str]
    outputs: _containers.ScalarMap[str, str]
    output_files: _containers.RepeatedScalarFieldContainer[str]
    artifacts: _containers.RepeatedScalarFieldContainer[str]
    execution_time_ms: float
    memory_usage_mb: float
    operations_performed: int
    tool_metrics: _containers.ScalarMap[str, float]
    success: bool
    exit_code: str
    error_message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    execution_environment: _containers.ScalarMap[str, str]
    dependencies: _containers.RepeatedScalarFieldContainer[str]
    configuration_used: str
    def __init__(self, tool_name: _Optional[str] = ..., tool_version: _Optional[str] = ..., tool_action: _Optional[str] = ..., inputs: _Optional[_Mapping[str, str]] = ..., input_files: _Optional[_Iterable[str]] = ..., input_parameters: _Optional[_Mapping[str, str]] = ..., outputs: _Optional[_Mapping[str, str]] = ..., output_files: _Optional[_Iterable[str]] = ..., artifacts: _Optional[_Iterable[str]] = ..., execution_time_ms: _Optional[float] = ..., memory_usage_mb: _Optional[float] = ..., operations_performed: _Optional[int] = ..., tool_metrics: _Optional[_Mapping[str, float]] = ..., success: bool = ..., exit_code: _Optional[str] = ..., error_message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., execution_environment: _Optional[_Mapping[str, str]] = ..., dependencies: _Optional[_Iterable[str]] = ..., configuration_used: _Optional[str] = ...) -> None: ...

class RecordExecutionResultRequest(_message.Message):
    __slots__ = ("result", "validate_result", "store_artifacts", "update_learning", "notify_stakeholders", "storage_location", "artifact_locations", "storage_metadata", "extract_patterns", "update_performance_models", "generate_insights", "recording_context", "session_id", "user_id")
    class StorageMetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class RecordingContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    RESULT_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_RESULT_FIELD_NUMBER: _ClassVar[int]
    STORE_ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    UPDATE_LEARNING_FIELD_NUMBER: _ClassVar[int]
    NOTIFY_STAKEHOLDERS_FIELD_NUMBER: _ClassVar[int]
    STORAGE_LOCATION_FIELD_NUMBER: _ClassVar[int]
    ARTIFACT_LOCATIONS_FIELD_NUMBER: _ClassVar[int]
    STORAGE_METADATA_FIELD_NUMBER: _ClassVar[int]
    EXTRACT_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    UPDATE_PERFORMANCE_MODELS_FIELD_NUMBER: _ClassVar[int]
    GENERATE_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    RECORDING_CONTEXT_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    result: ExecutionResult
    validate_result: bool
    store_artifacts: bool
    update_learning: bool
    notify_stakeholders: bool
    storage_location: str
    artifact_locations: _containers.RepeatedScalarFieldContainer[str]
    storage_metadata: _containers.ScalarMap[str, str]
    extract_patterns: bool
    update_performance_models: bool
    generate_insights: bool
    recording_context: _containers.ScalarMap[str, str]
    session_id: str
    user_id: str
    def __init__(self, result: _Optional[_Union[ExecutionResult, _Mapping]] = ..., validate_result: bool = ..., store_artifacts: bool = ..., update_learning: bool = ..., notify_stakeholders: bool = ..., storage_location: _Optional[str] = ..., artifact_locations: _Optional[_Iterable[str]] = ..., storage_metadata: _Optional[_Mapping[str, str]] = ..., extract_patterns: bool = ..., update_performance_models: bool = ..., generate_insights: bool = ..., recording_context: _Optional[_Mapping[str, str]] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ...) -> None: ...

class RecordExecutionResultResponse(_message.Message):
    __slots__ = ("result_id", "success", "message", "warnings", "stored_artifacts", "storage_details", "extracted_patterns", "learning_updates", "generated_insights", "validation_passed", "validation_issues", "validation_scores")
    class StorageDetailsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class LearningUpdatesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ValidationScoresEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    RESULT_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    STORED_ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    STORAGE_DETAILS_FIELD_NUMBER: _ClassVar[int]
    EXTRACTED_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    LEARNING_UPDATES_FIELD_NUMBER: _ClassVar[int]
    GENERATED_INSIGHTS_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_PASSED_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_ISSUES_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_SCORES_FIELD_NUMBER: _ClassVar[int]
    result_id: str
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    stored_artifacts: _containers.RepeatedScalarFieldContainer[str]
    storage_details: _containers.ScalarMap[str, str]
    extracted_patterns: _containers.RepeatedScalarFieldContainer[str]
    learning_updates: _containers.ScalarMap[str, float]
    generated_insights: _containers.RepeatedScalarFieldContainer[str]
    validation_passed: bool
    validation_issues: _containers.RepeatedScalarFieldContainer[str]
    validation_scores: _containers.ScalarMap[str, float]
    def __init__(self, result_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., stored_artifacts: _Optional[_Iterable[str]] = ..., storage_details: _Optional[_Mapping[str, str]] = ..., extracted_patterns: _Optional[_Iterable[str]] = ..., learning_updates: _Optional[_Mapping[str, float]] = ..., generated_insights: _Optional[_Iterable[str]] = ..., validation_passed: bool = ..., validation_issues: _Optional[_Iterable[str]] = ..., validation_scores: _Optional[_Mapping[str, float]] = ...) -> None: ...

class GetExecutionResultRequest(_message.Message):
    __slots__ = ("result_id", "include_details", "include_artifacts", "include_feedback", "include_performance_metrics")
    RESULT_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_DETAILS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    result_id: str
    include_details: bool
    include_artifacts: bool
    include_feedback: bool
    include_performance_metrics: bool
    def __init__(self, result_id: _Optional[str] = ..., include_details: bool = ..., include_artifacts: bool = ..., include_feedback: bool = ..., include_performance_metrics: bool = ...) -> None: ...

class GetExecutionResultResponse(_message.Message):
    __slots__ = ("result", "subtask_results", "tool_executions", "success", "message", "artifact_locations", "additional_data")
    class AdditionalDataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    RESULT_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_RESULTS_FIELD_NUMBER: _ClassVar[int]
    TOOL_EXECUTIONS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    ARTIFACT_LOCATIONS_FIELD_NUMBER: _ClassVar[int]
    ADDITIONAL_DATA_FIELD_NUMBER: _ClassVar[int]
    result: ExecutionResult
    subtask_results: _containers.RepeatedCompositeFieldContainer[SubTaskResult]
    tool_executions: _containers.RepeatedCompositeFieldContainer[ToolExecution]
    success: bool
    message: str
    artifact_locations: _containers.RepeatedScalarFieldContainer[str]
    additional_data: _containers.ScalarMap[str, str]
    def __init__(self, result: _Optional[_Union[ExecutionResult, _Mapping]] = ..., subtask_results: _Optional[_Iterable[_Union[SubTaskResult, _Mapping]]] = ..., tool_executions: _Optional[_Iterable[_Union[ToolExecution, _Mapping]]] = ..., success: bool = ..., message: _Optional[str] = ..., artifact_locations: _Optional[_Iterable[str]] = ..., additional_data: _Optional[_Mapping[str, str]] = ...) -> None: ...

class ListExecutionResultsRequest(_message.Message):
    __slots__ = ("type_filter", "status_filter", "plan_id_filter", "source_service_filter", "session_id_filter", "user_id_filter", "created_after", "created_before", "completed_after", "completed_before", "successful_only", "min_quality_score", "max_execution_time", "text_search", "tag_filter", "limit", "offset", "sort_by", "sort_descending")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    STATUS_FILTER_FIELD_NUMBER: _ClassVar[int]
    PLAN_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FILTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_AFTER_FIELD_NUMBER: _ClassVar[int]
    CREATED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AFTER_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_BEFORE_FIELD_NUMBER: _ClassVar[int]
    SUCCESSFUL_ONLY_FIELD_NUMBER: _ClassVar[int]
    MIN_QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    MAX_EXECUTION_TIME_FIELD_NUMBER: _ClassVar[int]
    TEXT_SEARCH_FIELD_NUMBER: _ClassVar[int]
    TAG_FILTER_FIELD_NUMBER: _ClassVar[int]
    LIMIT_FIELD_NUMBER: _ClassVar[int]
    OFFSET_FIELD_NUMBER: _ClassVar[int]
    SORT_BY_FIELD_NUMBER: _ClassVar[int]
    SORT_DESCENDING_FIELD_NUMBER: _ClassVar[int]
    type_filter: ExecutionType
    status_filter: ExecutionStatus
    plan_id_filter: str
    source_service_filter: str
    session_id_filter: str
    user_id_filter: str
    created_after: _timestamp_pb2.Timestamp
    created_before: _timestamp_pb2.Timestamp
    completed_after: _timestamp_pb2.Timestamp
    completed_before: _timestamp_pb2.Timestamp
    successful_only: bool
    min_quality_score: float
    max_execution_time: float
    text_search: str
    tag_filter: _containers.RepeatedScalarFieldContainer[str]
    limit: int
    offset: int
    sort_by: str
    sort_descending: bool
    def __init__(self, type_filter: _Optional[_Union[ExecutionType, str]] = ..., status_filter: _Optional[_Union[ExecutionStatus, str]] = ..., plan_id_filter: _Optional[str] = ..., source_service_filter: _Optional[str] = ..., session_id_filter: _Optional[str] = ..., user_id_filter: _Optional[str] = ..., created_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., created_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_after: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_before: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., successful_only: bool = ..., min_quality_score: _Optional[float] = ..., max_execution_time: _Optional[float] = ..., text_search: _Optional[str] = ..., tag_filter: _Optional[_Iterable[str]] = ..., limit: _Optional[int] = ..., offset: _Optional[int] = ..., sort_by: _Optional[str] = ..., sort_descending: bool = ...) -> None: ...

class ListExecutionResultsResponse(_message.Message):
    __slots__ = ("results", "total_count", "success", "message", "returned_count", "next_offset", "has_more", "status_counts", "type_counts", "quality_distribution")
    class StatusCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class TypeCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class QualityDistributionEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RETURNED_COUNT_FIELD_NUMBER: _ClassVar[int]
    NEXT_OFFSET_FIELD_NUMBER: _ClassVar[int]
    HAS_MORE_FIELD_NUMBER: _ClassVar[int]
    STATUS_COUNTS_FIELD_NUMBER: _ClassVar[int]
    TYPE_COUNTS_FIELD_NUMBER: _ClassVar[int]
    QUALITY_DISTRIBUTION_FIELD_NUMBER: _ClassVar[int]
    results: _containers.RepeatedCompositeFieldContainer[ExecutionResult]
    total_count: int
    success: bool
    message: str
    returned_count: int
    next_offset: int
    has_more: bool
    status_counts: _containers.ScalarMap[str, int]
    type_counts: _containers.ScalarMap[str, int]
    quality_distribution: _containers.ScalarMap[str, float]
    def __init__(self, results: _Optional[_Iterable[_Union[ExecutionResult, _Mapping]]] = ..., total_count: _Optional[int] = ..., success: bool = ..., message: _Optional[str] = ..., returned_count: _Optional[int] = ..., next_offset: _Optional[int] = ..., has_more: bool = ..., status_counts: _Optional[_Mapping[str, int]] = ..., type_counts: _Optional[_Mapping[str, int]] = ..., quality_distribution: _Optional[_Mapping[str, float]] = ...) -> None: ...

class UpdateExecutionResultRequest(_message.Message):
    __slots__ = ("result_id", "status", "success", "result_message", "results", "quality_score", "feedback", "improvement_suggestions", "metadata", "update_timestamp", "validate_updates", "notify_changes")
    class ResultsEntry(_message.Message):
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
    RESULT_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    RESULT_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_UPDATES_FIELD_NUMBER: _ClassVar[int]
    NOTIFY_CHANGES_FIELD_NUMBER: _ClassVar[int]
    result_id: str
    status: ExecutionStatus
    success: bool
    result_message: str
    results: _containers.ScalarMap[str, str]
    quality_score: float
    feedback: ExecutionFeedback
    improvement_suggestions: _containers.RepeatedScalarFieldContainer[str]
    metadata: _containers.ScalarMap[str, str]
    update_timestamp: bool
    validate_updates: bool
    notify_changes: bool
    def __init__(self, result_id: _Optional[str] = ..., status: _Optional[_Union[ExecutionStatus, str]] = ..., success: bool = ..., result_message: _Optional[str] = ..., results: _Optional[_Mapping[str, str]] = ..., quality_score: _Optional[float] = ..., feedback: _Optional[_Union[ExecutionFeedback, _Mapping]] = ..., improvement_suggestions: _Optional[_Iterable[str]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., update_timestamp: bool = ..., validate_updates: bool = ..., notify_changes: bool = ...) -> None: ...

class UpdateExecutionResultResponse(_message.Message):
    __slots__ = ("updated_result", "success", "message", "warnings", "updated_metrics")
    class UpdatedMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    UPDATED_RESULT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    UPDATED_METRICS_FIELD_NUMBER: _ClassVar[int]
    updated_result: ExecutionResult
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    updated_metrics: _containers.ScalarMap[str, float]
    def __init__(self, updated_result: _Optional[_Union[ExecutionResult, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., updated_metrics: _Optional[_Mapping[str, float]] = ...) -> None: ...

class DeleteExecutionResultRequest(_message.Message):
    __slots__ = ("result_id", "soft_delete", "delete_artifacts", "reason", "cascade_delete")
    RESULT_ID_FIELD_NUMBER: _ClassVar[int]
    SOFT_DELETE_FIELD_NUMBER: _ClassVar[int]
    DELETE_ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    REASON_FIELD_NUMBER: _ClassVar[int]
    CASCADE_DELETE_FIELD_NUMBER: _ClassVar[int]
    result_id: str
    soft_delete: bool
    delete_artifacts: bool
    reason: str
    cascade_delete: bool
    def __init__(self, result_id: _Optional[str] = ..., soft_delete: bool = ..., delete_artifacts: bool = ..., reason: _Optional[str] = ..., cascade_delete: bool = ...) -> None: ...

class DeleteExecutionResultResponse(_message.Message):
    __slots__ = ("success", "message", "deleted_result_ids", "deleted_artifact_locations", "deleted_count")
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    DELETED_RESULT_IDS_FIELD_NUMBER: _ClassVar[int]
    DELETED_ARTIFACT_LOCATIONS_FIELD_NUMBER: _ClassVar[int]
    DELETED_COUNT_FIELD_NUMBER: _ClassVar[int]
    success: bool
    message: str
    deleted_result_ids: _containers.RepeatedScalarFieldContainer[str]
    deleted_artifact_locations: _containers.RepeatedScalarFieldContainer[str]
    deleted_count: int
    def __init__(self, success: bool = ..., message: _Optional[str] = ..., deleted_result_ids: _Optional[_Iterable[str]] = ..., deleted_artifact_locations: _Optional[_Iterable[str]] = ..., deleted_count: _Optional[int] = ...) -> None: ...

class GetExecutionStatisticsRequest(_message.Message):
    __slots__ = ("type_filter", "source_service_filter", "start_time", "end_time", "include_performance_metrics", "include_success_rates", "include_quality_analysis", "include_resource_usage", "include_temporal_trends", "include_tool_analysis")
    TYPE_FILTER_FIELD_NUMBER: _ClassVar[int]
    SOURCE_SERVICE_FILTER_FIELD_NUMBER: _ClassVar[int]
    START_TIME_FIELD_NUMBER: _ClassVar[int]
    END_TIME_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SUCCESS_RATES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_QUALITY_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_RESOURCE_USAGE_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TEMPORAL_TRENDS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_TOOL_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    type_filter: ExecutionType
    source_service_filter: str
    start_time: _timestamp_pb2.Timestamp
    end_time: _timestamp_pb2.Timestamp
    include_performance_metrics: bool
    include_success_rates: bool
    include_quality_analysis: bool
    include_resource_usage: bool
    include_temporal_trends: bool
    include_tool_analysis: bool
    def __init__(self, type_filter: _Optional[_Union[ExecutionType, str]] = ..., source_service_filter: _Optional[str] = ..., start_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., end_time: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., include_performance_metrics: bool = ..., include_success_rates: bool = ..., include_quality_analysis: bool = ..., include_resource_usage: bool = ..., include_temporal_trends: bool = ..., include_tool_analysis: bool = ...) -> None: ...

class GetExecutionStatisticsResponse(_message.Message):
    __slots__ = ("statistics", "success", "message")
    STATISTICS_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    statistics: ExecutionStatistics
    success: bool
    message: str
    def __init__(self, statistics: _Optional[_Union[ExecutionStatistics, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class ExecutionStatistics(_message.Message):
    __slots__ = ("total_executions", "executions_by_type", "executions_by_status", "executions_by_service", "overall_success_rate", "success_rate_by_type", "success_rate_by_service", "average_execution_time_ms", "median_execution_time_ms", "p95_execution_time_ms", "p99_execution_time_ms", "average_quality_score", "median_quality_score", "quality_distribution", "high_quality_executions", "total_resource_usage", "average_memory_usage_mb", "peak_memory_usage_mb", "total_cost", "tool_usage_counts", "tool_success_rates", "average_tool_execution_times", "most_used_tools", "executions_over_time", "success_rate_over_time", "execution_time_over_time", "quality_score_over_time", "error_counts", "error_rates", "common_errors", "failure_patterns", "average_user_satisfaction", "feedback_categories", "common_issues", "improvement_suggestions")
    class ExecutionsByTypeEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class ExecutionsByStatusEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class ExecutionsByServiceEntry(_message.Message):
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
    class QualityDistributionEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class TotalResourceUsageEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ToolUsageCountsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    class ToolSuccessRatesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class AverageToolExecutionTimesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ExecutionsOverTimeEntry(_message.Message):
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
    class QualityScoreOverTimeEntry(_message.Message):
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
    class FeedbackCategoriesEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: int
        def __init__(self, key: _Optional[str] = ..., value: _Optional[int] = ...) -> None: ...
    TOTAL_EXECUTIONS_FIELD_NUMBER: _ClassVar[int]
    EXECUTIONS_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    EXECUTIONS_BY_STATUS_FIELD_NUMBER: _ClassVar[int]
    EXECUTIONS_BY_SERVICE_FIELD_NUMBER: _ClassVar[int]
    OVERALL_SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_BY_TYPE_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_BY_SERVICE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    MEDIAN_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P95_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    P99_EXECUTION_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    MEDIAN_QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    QUALITY_DISTRIBUTION_FIELD_NUMBER: _ClassVar[int]
    HIGH_QUALITY_EXECUTIONS_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RESOURCE_USAGE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_MEMORY_USAGE_MB_FIELD_NUMBER: _ClassVar[int]
    PEAK_MEMORY_USAGE_MB_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COST_FIELD_NUMBER: _ClassVar[int]
    TOOL_USAGE_COUNTS_FIELD_NUMBER: _ClassVar[int]
    TOOL_SUCCESS_RATES_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_TOOL_EXECUTION_TIMES_FIELD_NUMBER: _ClassVar[int]
    MOST_USED_TOOLS_FIELD_NUMBER: _ClassVar[int]
    EXECUTIONS_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_TIME_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_OVER_TIME_FIELD_NUMBER: _ClassVar[int]
    ERROR_COUNTS_FIELD_NUMBER: _ClassVar[int]
    ERROR_RATES_FIELD_NUMBER: _ClassVar[int]
    COMMON_ERRORS_FIELD_NUMBER: _ClassVar[int]
    FAILURE_PATTERNS_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_USER_SATISFACTION_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_CATEGORIES_FIELD_NUMBER: _ClassVar[int]
    COMMON_ISSUES_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    total_executions: int
    executions_by_type: _containers.ScalarMap[str, int]
    executions_by_status: _containers.ScalarMap[str, int]
    executions_by_service: _containers.ScalarMap[str, int]
    overall_success_rate: float
    success_rate_by_type: _containers.ScalarMap[str, float]
    success_rate_by_service: _containers.ScalarMap[str, float]
    average_execution_time_ms: float
    median_execution_time_ms: float
    p95_execution_time_ms: float
    p99_execution_time_ms: float
    average_quality_score: float
    median_quality_score: float
    quality_distribution: _containers.ScalarMap[str, int]
    high_quality_executions: int
    total_resource_usage: _containers.ScalarMap[str, float]
    average_memory_usage_mb: float
    peak_memory_usage_mb: float
    total_cost: float
    tool_usage_counts: _containers.ScalarMap[str, int]
    tool_success_rates: _containers.ScalarMap[str, float]
    average_tool_execution_times: _containers.ScalarMap[str, float]
    most_used_tools: _containers.RepeatedScalarFieldContainer[str]
    executions_over_time: _containers.ScalarMap[str, int]
    success_rate_over_time: _containers.ScalarMap[str, float]
    execution_time_over_time: _containers.ScalarMap[str, float]
    quality_score_over_time: _containers.ScalarMap[str, float]
    error_counts: _containers.ScalarMap[str, int]
    error_rates: _containers.ScalarMap[str, float]
    common_errors: _containers.RepeatedScalarFieldContainer[str]
    failure_patterns: _containers.RepeatedScalarFieldContainer[str]
    average_user_satisfaction: float
    feedback_categories: _containers.ScalarMap[str, int]
    common_issues: _containers.RepeatedScalarFieldContainer[str]
    improvement_suggestions: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, total_executions: _Optional[int] = ..., executions_by_type: _Optional[_Mapping[str, int]] = ..., executions_by_status: _Optional[_Mapping[str, int]] = ..., executions_by_service: _Optional[_Mapping[str, int]] = ..., overall_success_rate: _Optional[float] = ..., success_rate_by_type: _Optional[_Mapping[str, float]] = ..., success_rate_by_service: _Optional[_Mapping[str, float]] = ..., average_execution_time_ms: _Optional[float] = ..., median_execution_time_ms: _Optional[float] = ..., p95_execution_time_ms: _Optional[float] = ..., p99_execution_time_ms: _Optional[float] = ..., average_quality_score: _Optional[float] = ..., median_quality_score: _Optional[float] = ..., quality_distribution: _Optional[_Mapping[str, int]] = ..., high_quality_executions: _Optional[int] = ..., total_resource_usage: _Optional[_Mapping[str, float]] = ..., average_memory_usage_mb: _Optional[float] = ..., peak_memory_usage_mb: _Optional[float] = ..., total_cost: _Optional[float] = ..., tool_usage_counts: _Optional[_Mapping[str, int]] = ..., tool_success_rates: _Optional[_Mapping[str, float]] = ..., average_tool_execution_times: _Optional[_Mapping[str, float]] = ..., most_used_tools: _Optional[_Iterable[str]] = ..., executions_over_time: _Optional[_Mapping[str, int]] = ..., success_rate_over_time: _Optional[_Mapping[str, float]] = ..., execution_time_over_time: _Optional[_Mapping[str, float]] = ..., quality_score_over_time: _Optional[_Mapping[str, float]] = ..., error_counts: _Optional[_Mapping[str, int]] = ..., error_rates: _Optional[_Mapping[str, float]] = ..., common_errors: _Optional[_Iterable[str]] = ..., failure_patterns: _Optional[_Iterable[str]] = ..., average_user_satisfaction: _Optional[float] = ..., feedback_categories: _Optional[_Mapping[str, int]] = ..., common_issues: _Optional[_Iterable[str]] = ..., improvement_suggestions: _Optional[_Iterable[str]] = ...) -> None: ...
