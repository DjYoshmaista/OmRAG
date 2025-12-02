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

class TaskType(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    TASK_TYPE_UNSPECIFIED: _ClassVar[TaskType]
    TASK_TYPE_RETRIEVAL: _ClassVar[TaskType]
    TASK_TYPE_PROCESSING: _ClassVar[TaskType]
    TASK_TYPE_ANALYSIS: _ClassVar[TaskType]
    TASK_TYPE_GENERATION: _ClassVar[TaskType]
    TASK_TYPE_VALIDATION: _ClassVar[TaskType]
    TASK_TYPE_COMMUNICATION: _ClassVar[TaskType]
    TASK_TYPE_COMPUTATION: _ClassVar[TaskType]
    TASK_TYPE_FILE_OPERATION: _ClassVar[TaskType]
    TASK_TYPE_API_CALL: _ClassVar[TaskType]
    TASK_TYPE_USER_INTERACTION: _ClassVar[TaskType]

class TaskStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    TASK_STATUS_UNSPECIFIED: _ClassVar[TaskStatus]
    TASK_STATUS_PENDING: _ClassVar[TaskStatus]
    TASK_STATUS_READY: _ClassVar[TaskStatus]
    TASK_STATUS_RUNNING: _ClassVar[TaskStatus]
    TASK_STATUS_COMPLETED: _ClassVar[TaskStatus]
    TASK_STATUS_FAILED: _ClassVar[TaskStatus]
    TASK_STATUS_CANCELLED: _ClassVar[TaskStatus]
    TASK_STATUS_BLOCKED: _ClassVar[TaskStatus]
    TASK_STATUS_RETRYING: _ClassVar[TaskStatus]
    TASK_STATUS_SKIPPED: _ClassVar[TaskStatus]

class PlanStatus(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    PLAN_STATUS_UNSPECIFIED: _ClassVar[PlanStatus]
    PLAN_STATUS_DRAFT: _ClassVar[PlanStatus]
    PLAN_STATUS_PROPOSED: _ClassVar[PlanStatus]
    PLAN_STATUS_APPROVED: _ClassVar[PlanStatus]
    PLAN_STATUS_ACTIVE: _ClassVar[PlanStatus]
    PLAN_STATUS_EXECUTING: _ClassVar[PlanStatus]
    PLAN_STATUS_COMPLETED: _ClassVar[PlanStatus]
    PLAN_STATUS_FAILED: _ClassVar[PlanStatus]
    PLAN_STATUS_CANCELLED: _ClassVar[PlanStatus]
    PLAN_STATUS_SUPERSEDED: _ClassVar[PlanStatus]
    PLAN_STATUS_ARCHIVED: _ClassVar[PlanStatus]

class ExecutionMode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    EXECUTION_MODE_UNSPECIFIED: _ClassVar[ExecutionMode]
    EXECUTION_MODE_SEQUENTIAL: _ClassVar[ExecutionMode]
    EXECUTION_MODE_PARALLEL: _ClassVar[ExecutionMode]
    EXECUTION_MODE_ADAPTIVE: _ClassVar[ExecutionMode]
    EXECUTION_MODE_INTERACTIVE: _ClassVar[ExecutionMode]
    EXECUTION_MODE_BATCH: _ClassVar[ExecutionMode]

class ErrorHandlingMode(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    ERROR_HANDLING_MODE_UNSPECIFIED: _ClassVar[ErrorHandlingMode]
    ERROR_HANDLING_MODE_STOP_ON_ERROR: _ClassVar[ErrorHandlingMode]
    ERROR_HANDLING_MODE_RETRY_AND_CONTINUE: _ClassVar[ErrorHandlingMode]
    ERROR_HANDLING_MODE_SKIP_AND_CONTINUE: _ClassVar[ErrorHandlingMode]
    ERROR_HANDLING_MODE_ESCALATE: _ClassVar[ErrorHandlingMode]
    ERROR_HANDLING_MODE_ADAPTIVE: _ClassVar[ErrorHandlingMode]
TASK_TYPE_UNSPECIFIED: TaskType
TASK_TYPE_RETRIEVAL: TaskType
TASK_TYPE_PROCESSING: TaskType
TASK_TYPE_ANALYSIS: TaskType
TASK_TYPE_GENERATION: TaskType
TASK_TYPE_VALIDATION: TaskType
TASK_TYPE_COMMUNICATION: TaskType
TASK_TYPE_COMPUTATION: TaskType
TASK_TYPE_FILE_OPERATION: TaskType
TASK_TYPE_API_CALL: TaskType
TASK_TYPE_USER_INTERACTION: TaskType
TASK_STATUS_UNSPECIFIED: TaskStatus
TASK_STATUS_PENDING: TaskStatus
TASK_STATUS_READY: TaskStatus
TASK_STATUS_RUNNING: TaskStatus
TASK_STATUS_COMPLETED: TaskStatus
TASK_STATUS_FAILED: TaskStatus
TASK_STATUS_CANCELLED: TaskStatus
TASK_STATUS_BLOCKED: TaskStatus
TASK_STATUS_RETRYING: TaskStatus
TASK_STATUS_SKIPPED: TaskStatus
PLAN_STATUS_UNSPECIFIED: PlanStatus
PLAN_STATUS_DRAFT: PlanStatus
PLAN_STATUS_PROPOSED: PlanStatus
PLAN_STATUS_APPROVED: PlanStatus
PLAN_STATUS_ACTIVE: PlanStatus
PLAN_STATUS_EXECUTING: PlanStatus
PLAN_STATUS_COMPLETED: PlanStatus
PLAN_STATUS_FAILED: PlanStatus
PLAN_STATUS_CANCELLED: PlanStatus
PLAN_STATUS_SUPERSEDED: PlanStatus
PLAN_STATUS_ARCHIVED: PlanStatus
EXECUTION_MODE_UNSPECIFIED: ExecutionMode
EXECUTION_MODE_SEQUENTIAL: ExecutionMode
EXECUTION_MODE_PARALLEL: ExecutionMode
EXECUTION_MODE_ADAPTIVE: ExecutionMode
EXECUTION_MODE_INTERACTIVE: ExecutionMode
EXECUTION_MODE_BATCH: ExecutionMode
ERROR_HANDLING_MODE_UNSPECIFIED: ErrorHandlingMode
ERROR_HANDLING_MODE_STOP_ON_ERROR: ErrorHandlingMode
ERROR_HANDLING_MODE_RETRY_AND_CONTINUE: ErrorHandlingMode
ERROR_HANDLING_MODE_SKIP_AND_CONTINUE: ErrorHandlingMode
ERROR_HANDLING_MODE_ESCALATE: ErrorHandlingMode
ERROR_HANDLING_MODE_ADAPTIVE: ErrorHandlingMode

class Plan(_message.Message):
    __slots__ = ("id", "created_at", "updated_at", "expires_at", "strategy", "approach", "category", "domain", "title", "description", "tags", "metadata", "subtasks", "dependencies", "prerequisites", "confidence", "feasibility", "complexity", "difficulty", "estimated_duration", "estimated_cost", "required_tools", "required_resources", "risks", "overall_risk", "mitigation_strategies", "alternative_plans", "contingencies", "has_fallback", "constraints", "environment_requirements", "security_considerations", "performance_targets", "quality_metrics", "source_episode_ids", "source_principle_ids", "planning_method", "planning_metrics", "version", "status", "parent_plan_id", "child_plan_ids", "execution_count", "success_rate", "average_execution_time", "last_executed", "feedback_history", "improvement_suggestions", "needs_revision", "revision_reason")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class EnvironmentRequirementsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    class PerformanceTargetsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class PlanningMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class ImprovementSuggestionsEntry(_message.Message):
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
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    APPROACH_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    SUBTASKS_FIELD_NUMBER: _ClassVar[int]
    DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    PREREQUISITES_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    FEASIBILITY_FIELD_NUMBER: _ClassVar[int]
    COMPLEXITY_FIELD_NUMBER: _ClassVar[int]
    DIFFICULTY_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_DURATION_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COST_FIELD_NUMBER: _ClassVar[int]
    REQUIRED_TOOLS_FIELD_NUMBER: _ClassVar[int]
    REQUIRED_RESOURCES_FIELD_NUMBER: _ClassVar[int]
    RISKS_FIELD_NUMBER: _ClassVar[int]
    OVERALL_RISK_FIELD_NUMBER: _ClassVar[int]
    MITIGATION_STRATEGIES_FIELD_NUMBER: _ClassVar[int]
    ALTERNATIVE_PLANS_FIELD_NUMBER: _ClassVar[int]
    CONTINGENCIES_FIELD_NUMBER: _ClassVar[int]
    HAS_FALLBACK_FIELD_NUMBER: _ClassVar[int]
    CONSTRAINTS_FIELD_NUMBER: _ClassVar[int]
    ENVIRONMENT_REQUIREMENTS_FIELD_NUMBER: _ClassVar[int]
    SECURITY_CONSIDERATIONS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_TARGETS_FIELD_NUMBER: _ClassVar[int]
    QUALITY_METRICS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_EPISODE_IDS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    PLANNING_METHOD_FIELD_NUMBER: _ClassVar[int]
    PLANNING_METRICS_FIELD_NUMBER: _ClassVar[int]
    VERSION_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    PARENT_PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    CHILD_PLAN_IDS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_COUNT_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATE_FIELD_NUMBER: _ClassVar[int]
    AVERAGE_EXECUTION_TIME_FIELD_NUMBER: _ClassVar[int]
    LAST_EXECUTED_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_HISTORY_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    NEEDS_REVISION_FIELD_NUMBER: _ClassVar[int]
    REVISION_REASON_FIELD_NUMBER: _ClassVar[int]
    id: str
    created_at: _timestamp_pb2.Timestamp
    updated_at: _timestamp_pb2.Timestamp
    expires_at: _timestamp_pb2.Timestamp
    strategy: str
    approach: str
    category: str
    domain: str
    title: str
    description: str
    tags: _containers.RepeatedScalarFieldContainer[str]
    metadata: _containers.ScalarMap[str, str]
    subtasks: _containers.RepeatedCompositeFieldContainer[SubTask]
    dependencies: _containers.RepeatedScalarFieldContainer[str]
    prerequisites: _containers.RepeatedScalarFieldContainer[str]
    confidence: float
    feasibility: float
    complexity: float
    difficulty: int
    estimated_duration: float
    estimated_cost: float
    required_tools: _containers.RepeatedScalarFieldContainer[str]
    required_resources: _containers.RepeatedScalarFieldContainer[str]
    risks: _containers.RepeatedCompositeFieldContainer[RiskFactor]
    overall_risk: float
    mitigation_strategies: _containers.RepeatedScalarFieldContainer[str]
    alternative_plans: _containers.RepeatedCompositeFieldContainer[Plan]
    contingencies: _containers.RepeatedCompositeFieldContainer[ContingencyPlan]
    has_fallback: bool
    constraints: _containers.RepeatedCompositeFieldContainer[ExecutionConstraint]
    environment_requirements: _containers.ScalarMap[str, str]
    security_considerations: _containers.RepeatedScalarFieldContainer[str]
    performance_targets: _containers.ScalarMap[str, float]
    quality_metrics: _containers.RepeatedCompositeFieldContainer[QualityMetric]
    source_episode_ids: _containers.RepeatedScalarFieldContainer[str]
    source_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    planning_method: str
    planning_metrics: _containers.ScalarMap[str, float]
    version: int
    status: PlanStatus
    parent_plan_id: str
    child_plan_ids: _containers.RepeatedScalarFieldContainer[str]
    execution_count: int
    success_rate: float
    average_execution_time: float
    last_executed: _timestamp_pb2.Timestamp
    feedback_history: _containers.RepeatedCompositeFieldContainer[ExecutionFeedback]
    improvement_suggestions: _containers.ScalarMap[str, float]
    needs_revision: bool
    revision_reason: str
    def __init__(self, id: _Optional[str] = ..., created_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., updated_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., expires_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., strategy: _Optional[str] = ..., approach: _Optional[str] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., tags: _Optional[_Iterable[str]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., subtasks: _Optional[_Iterable[_Union[SubTask, _Mapping]]] = ..., dependencies: _Optional[_Iterable[str]] = ..., prerequisites: _Optional[_Iterable[str]] = ..., confidence: _Optional[float] = ..., feasibility: _Optional[float] = ..., complexity: _Optional[float] = ..., difficulty: _Optional[int] = ..., estimated_duration: _Optional[float] = ..., estimated_cost: _Optional[float] = ..., required_tools: _Optional[_Iterable[str]] = ..., required_resources: _Optional[_Iterable[str]] = ..., risks: _Optional[_Iterable[_Union[RiskFactor, _Mapping]]] = ..., overall_risk: _Optional[float] = ..., mitigation_strategies: _Optional[_Iterable[str]] = ..., alternative_plans: _Optional[_Iterable[_Union[Plan, _Mapping]]] = ..., contingencies: _Optional[_Iterable[_Union[ContingencyPlan, _Mapping]]] = ..., has_fallback: bool = ..., constraints: _Optional[_Iterable[_Union[ExecutionConstraint, _Mapping]]] = ..., environment_requirements: _Optional[_Mapping[str, str]] = ..., security_considerations: _Optional[_Iterable[str]] = ..., performance_targets: _Optional[_Mapping[str, float]] = ..., quality_metrics: _Optional[_Iterable[_Union[QualityMetric, _Mapping]]] = ..., source_episode_ids: _Optional[_Iterable[str]] = ..., source_principle_ids: _Optional[_Iterable[str]] = ..., planning_method: _Optional[str] = ..., planning_metrics: _Optional[_Mapping[str, float]] = ..., version: _Optional[int] = ..., status: _Optional[_Union[PlanStatus, str]] = ..., parent_plan_id: _Optional[str] = ..., child_plan_ids: _Optional[_Iterable[str]] = ..., execution_count: _Optional[int] = ..., success_rate: _Optional[float] = ..., average_execution_time: _Optional[float] = ..., last_executed: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., feedback_history: _Optional[_Iterable[_Union[ExecutionFeedback, _Mapping]]] = ..., improvement_suggestions: _Optional[_Mapping[str, float]] = ..., needs_revision: bool = ..., revision_reason: _Optional[str] = ...) -> None: ...

class SubTask(_message.Message):
    __slots__ = ("id", "sequence", "title", "description", "type", "category", "domain", "action", "parameters", "inputs", "outputs", "depends_on", "prerequisites", "is_parallelizable", "required_tools", "required_resources", "estimated_duration", "estimated_cost", "confidence", "validation", "success_indicators", "failure_indicators", "error_handling", "max_retries", "retry_delay", "status", "started_at", "completed_at", "actual_duration", "success", "results", "output_data", "artifacts", "performance_metrics", "feedback", "quality_score", "improvement_suggestions")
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
    ID_FIELD_NUMBER: _ClassVar[int]
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TYPE_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    INPUTS_FIELD_NUMBER: _ClassVar[int]
    OUTPUTS_FIELD_NUMBER: _ClassVar[int]
    DEPENDS_ON_FIELD_NUMBER: _ClassVar[int]
    PREREQUISITES_FIELD_NUMBER: _ClassVar[int]
    IS_PARALLELIZABLE_FIELD_NUMBER: _ClassVar[int]
    REQUIRED_TOOLS_FIELD_NUMBER: _ClassVar[int]
    REQUIRED_RESOURCES_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_DURATION_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COST_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_INDICATORS_FIELD_NUMBER: _ClassVar[int]
    FAILURE_INDICATORS_FIELD_NUMBER: _ClassVar[int]
    ERROR_HANDLING_FIELD_NUMBER: _ClassVar[int]
    MAX_RETRIES_FIELD_NUMBER: _ClassVar[int]
    RETRY_DELAY_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    ACTUAL_DURATION_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    OUTPUT_DATA_FIELD_NUMBER: _ClassVar[int]
    ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    QUALITY_SCORE_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENT_SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    id: str
    sequence: int
    title: str
    description: str
    type: TaskType
    category: str
    domain: str
    action: str
    parameters: _containers.ScalarMap[str, str]
    inputs: _containers.RepeatedScalarFieldContainer[str]
    outputs: _containers.RepeatedScalarFieldContainer[str]
    depends_on: _containers.RepeatedScalarFieldContainer[str]
    prerequisites: _containers.RepeatedScalarFieldContainer[str]
    is_parallelizable: bool
    required_tools: _containers.RepeatedScalarFieldContainer[str]
    required_resources: _containers.RepeatedScalarFieldContainer[str]
    estimated_duration: float
    estimated_cost: float
    confidence: float
    validation: _containers.RepeatedCompositeFieldContainer[ValidationCriteria]
    success_indicators: _containers.RepeatedScalarFieldContainer[str]
    failure_indicators: _containers.RepeatedScalarFieldContainer[str]
    error_handling: _containers.RepeatedCompositeFieldContainer[ErrorHandlingStrategy]
    max_retries: int
    retry_delay: float
    status: TaskStatus
    started_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    actual_duration: float
    success: bool
    results: _containers.ScalarMap[str, str]
    output_data: str
    artifacts: _containers.RepeatedScalarFieldContainer[str]
    performance_metrics: _containers.ScalarMap[str, float]
    feedback: str
    quality_score: float
    improvement_suggestions: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, id: _Optional[str] = ..., sequence: _Optional[int] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., type: _Optional[_Union[TaskType, str]] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., action: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., inputs: _Optional[_Iterable[str]] = ..., outputs: _Optional[_Iterable[str]] = ..., depends_on: _Optional[_Iterable[str]] = ..., prerequisites: _Optional[_Iterable[str]] = ..., is_parallelizable: bool = ..., required_tools: _Optional[_Iterable[str]] = ..., required_resources: _Optional[_Iterable[str]] = ..., estimated_duration: _Optional[float] = ..., estimated_cost: _Optional[float] = ..., confidence: _Optional[float] = ..., validation: _Optional[_Iterable[_Union[ValidationCriteria, _Mapping]]] = ..., success_indicators: _Optional[_Iterable[str]] = ..., failure_indicators: _Optional[_Iterable[str]] = ..., error_handling: _Optional[_Iterable[_Union[ErrorHandlingStrategy, _Mapping]]] = ..., max_retries: _Optional[int] = ..., retry_delay: _Optional[float] = ..., status: _Optional[_Union[TaskStatus, str]] = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., actual_duration: _Optional[float] = ..., success: bool = ..., results: _Optional[_Mapping[str, str]] = ..., output_data: _Optional[str] = ..., artifacts: _Optional[_Iterable[str]] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., feedback: _Optional[str] = ..., quality_score: _Optional[float] = ..., improvement_suggestions: _Optional[_Iterable[str]] = ...) -> None: ...

class RiskFactor(_message.Message):
    __slots__ = ("type", "description", "probability", "impact", "overall_risk", "affected_components", "mitigation_strategies")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PROBABILITY_FIELD_NUMBER: _ClassVar[int]
    IMPACT_FIELD_NUMBER: _ClassVar[int]
    OVERALL_RISK_FIELD_NUMBER: _ClassVar[int]
    AFFECTED_COMPONENTS_FIELD_NUMBER: _ClassVar[int]
    MITIGATION_STRATEGIES_FIELD_NUMBER: _ClassVar[int]
    type: str
    description: str
    probability: float
    impact: float
    overall_risk: float
    affected_components: _containers.RepeatedScalarFieldContainer[str]
    mitigation_strategies: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, type: _Optional[str] = ..., description: _Optional[str] = ..., probability: _Optional[float] = ..., impact: _Optional[float] = ..., overall_risk: _Optional[float] = ..., affected_components: _Optional[_Iterable[str]] = ..., mitigation_strategies: _Optional[_Iterable[str]] = ...) -> None: ...

class ContingencyPlan(_message.Message):
    __slots__ = ("trigger_condition", "description", "actions", "activation_threshold", "is_automatic", "priority")
    TRIGGER_CONDITION_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    ACTIONS_FIELD_NUMBER: _ClassVar[int]
    ACTIVATION_THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    IS_AUTOMATIC_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    trigger_condition: str
    description: str
    actions: _containers.RepeatedCompositeFieldContainer[ContingencyAction]
    activation_threshold: float
    is_automatic: bool
    priority: int
    def __init__(self, trigger_condition: _Optional[str] = ..., description: _Optional[str] = ..., actions: _Optional[_Iterable[_Union[ContingencyAction, _Mapping]]] = ..., activation_threshold: _Optional[float] = ..., is_automatic: bool = ..., priority: _Optional[int] = ...) -> None: ...

class ContingencyAction(_message.Message):
    __slots__ = ("action_type", "description", "parameters", "sequence", "delay_seconds")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ACTION_TYPE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    SEQUENCE_FIELD_NUMBER: _ClassVar[int]
    DELAY_SECONDS_FIELD_NUMBER: _ClassVar[int]
    action_type: str
    description: str
    parameters: _containers.ScalarMap[str, str]
    sequence: int
    delay_seconds: float
    def __init__(self, action_type: _Optional[str] = ..., description: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., sequence: _Optional[int] = ..., delay_seconds: _Optional[float] = ...) -> None: ...

class ExecutionConstraint(_message.Message):
    __slots__ = ("type", "description", "value", "unit", "is_hard_constraint", "priority")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    IS_HARD_CONSTRAINT_FIELD_NUMBER: _ClassVar[int]
    PRIORITY_FIELD_NUMBER: _ClassVar[int]
    type: str
    description: str
    value: str
    unit: str
    is_hard_constraint: bool
    priority: int
    def __init__(self, type: _Optional[str] = ..., description: _Optional[str] = ..., value: _Optional[str] = ..., unit: _Optional[str] = ..., is_hard_constraint: bool = ..., priority: _Optional[int] = ...) -> None: ...

class QualityMetric(_message.Message):
    __slots__ = ("name", "description", "target_value", "minimum_acceptable", "unit", "is_critical")
    NAME_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    TARGET_VALUE_FIELD_NUMBER: _ClassVar[int]
    MINIMUM_ACCEPTABLE_FIELD_NUMBER: _ClassVar[int]
    UNIT_FIELD_NUMBER: _ClassVar[int]
    IS_CRITICAL_FIELD_NUMBER: _ClassVar[int]
    name: str
    description: str
    target_value: float
    minimum_acceptable: float
    unit: str
    is_critical: bool
    def __init__(self, name: _Optional[str] = ..., description: _Optional[str] = ..., target_value: _Optional[float] = ..., minimum_acceptable: _Optional[float] = ..., unit: _Optional[str] = ..., is_critical: bool = ...) -> None: ...

class ValidationCriteria(_message.Message):
    __slots__ = ("name", "description", "validation_method", "parameters", "threshold", "is_required")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    NAME_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    VALIDATION_METHOD_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    THRESHOLD_FIELD_NUMBER: _ClassVar[int]
    IS_REQUIRED_FIELD_NUMBER: _ClassVar[int]
    name: str
    description: str
    validation_method: str
    parameters: _containers.ScalarMap[str, str]
    threshold: float
    is_required: bool
    def __init__(self, name: _Optional[str] = ..., description: _Optional[str] = ..., validation_method: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., threshold: _Optional[float] = ..., is_required: bool = ...) -> None: ...

class ErrorHandlingStrategy(_message.Message):
    __slots__ = ("error_type", "strategy", "parameters", "max_attempts", "backoff_factor", "escalate_on_failure")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ERROR_TYPE_FIELD_NUMBER: _ClassVar[int]
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    MAX_ATTEMPTS_FIELD_NUMBER: _ClassVar[int]
    BACKOFF_FACTOR_FIELD_NUMBER: _ClassVar[int]
    ESCALATE_ON_FAILURE_FIELD_NUMBER: _ClassVar[int]
    error_type: str
    strategy: str
    parameters: _containers.ScalarMap[str, str]
    max_attempts: int
    backoff_factor: float
    escalate_on_failure: bool
    def __init__(self, error_type: _Optional[str] = ..., strategy: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., max_attempts: _Optional[int] = ..., backoff_factor: _Optional[float] = ..., escalate_on_failure: bool = ...) -> None: ...

class ExecutionFeedback(_message.Message):
    __slots__ = ("execution_id", "timestamp", "overall_success", "subtask_feedback", "general_feedback", "issues_encountered", "suggestions", "performance_ratings")
    class PerformanceRatingsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    EXECUTION_ID_FIELD_NUMBER: _ClassVar[int]
    TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    OVERALL_SUCCESS_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    GENERAL_FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    ISSUES_ENCOUNTERED_FIELD_NUMBER: _ClassVar[int]
    SUGGESTIONS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_RATINGS_FIELD_NUMBER: _ClassVar[int]
    execution_id: str
    timestamp: _timestamp_pb2.Timestamp
    overall_success: float
    subtask_feedback: _containers.RepeatedCompositeFieldContainer[SubTaskFeedback]
    general_feedback: str
    issues_encountered: _containers.RepeatedScalarFieldContainer[str]
    suggestions: _containers.RepeatedScalarFieldContainer[str]
    performance_ratings: _containers.ScalarMap[str, float]
    def __init__(self, execution_id: _Optional[str] = ..., timestamp: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., overall_success: _Optional[float] = ..., subtask_feedback: _Optional[_Iterable[_Union[SubTaskFeedback, _Mapping]]] = ..., general_feedback: _Optional[str] = ..., issues_encountered: _Optional[_Iterable[str]] = ..., suggestions: _Optional[_Iterable[str]] = ..., performance_ratings: _Optional[_Mapping[str, float]] = ...) -> None: ...

class SubTaskFeedback(_message.Message):
    __slots__ = ("subtask_id", "success_rating", "quality_rating", "efficiency_rating", "feedback", "issues", "improvements")
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_RATING_FIELD_NUMBER: _ClassVar[int]
    QUALITY_RATING_FIELD_NUMBER: _ClassVar[int]
    EFFICIENCY_RATING_FIELD_NUMBER: _ClassVar[int]
    FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    ISSUES_FIELD_NUMBER: _ClassVar[int]
    IMPROVEMENTS_FIELD_NUMBER: _ClassVar[int]
    subtask_id: str
    success_rating: float
    quality_rating: float
    efficiency_rating: float
    feedback: str
    issues: _containers.RepeatedScalarFieldContainer[str]
    improvements: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, subtask_id: _Optional[str] = ..., success_rating: _Optional[float] = ..., quality_rating: _Optional[float] = ..., efficiency_rating: _Optional[float] = ..., feedback: _Optional[str] = ..., issues: _Optional[_Iterable[str]] = ..., improvements: _Optional[_Iterable[str]] = ...) -> None: ...

class CreatePlanRequest(_message.Message):
    __slots__ = ("problem_description", "category", "domain", "context", "objectives", "constraints", "preferences", "max_duration", "max_cost", "available_tools", "available_resources", "min_confidence", "min_feasibility", "max_difficulty", "include_alternatives", "include_contingencies", "risk_analysis", "planning_method", "source_episode_ids", "source_principle_ids", "use_learning", "metadata", "tags", "session_id", "user_id")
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
    PROBLEM_DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    CATEGORY_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    CONTEXT_FIELD_NUMBER: _ClassVar[int]
    OBJECTIVES_FIELD_NUMBER: _ClassVar[int]
    CONSTRAINTS_FIELD_NUMBER: _ClassVar[int]
    PREFERENCES_FIELD_NUMBER: _ClassVar[int]
    MAX_DURATION_FIELD_NUMBER: _ClassVar[int]
    MAX_COST_FIELD_NUMBER: _ClassVar[int]
    AVAILABLE_TOOLS_FIELD_NUMBER: _ClassVar[int]
    AVAILABLE_RESOURCES_FIELD_NUMBER: _ClassVar[int]
    MIN_CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    MIN_FEASIBILITY_FIELD_NUMBER: _ClassVar[int]
    MAX_DIFFICULTY_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ALTERNATIVES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_CONTINGENCIES_FIELD_NUMBER: _ClassVar[int]
    RISK_ANALYSIS_FIELD_NUMBER: _ClassVar[int]
    PLANNING_METHOD_FIELD_NUMBER: _ClassVar[int]
    SOURCE_EPISODE_IDS_FIELD_NUMBER: _ClassVar[int]
    SOURCE_PRINCIPLE_IDS_FIELD_NUMBER: _ClassVar[int]
    USE_LEARNING_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    problem_description: str
    category: str
    domain: str
    context: _containers.ScalarMap[str, str]
    objectives: _containers.RepeatedScalarFieldContainer[str]
    constraints: _containers.RepeatedScalarFieldContainer[str]
    preferences: _containers.RepeatedScalarFieldContainer[str]
    max_duration: float
    max_cost: float
    available_tools: _containers.RepeatedScalarFieldContainer[str]
    available_resources: _containers.RepeatedScalarFieldContainer[str]
    min_confidence: float
    min_feasibility: float
    max_difficulty: int
    include_alternatives: bool
    include_contingencies: bool
    risk_analysis: bool
    planning_method: str
    source_episode_ids: _containers.RepeatedScalarFieldContainer[str]
    source_principle_ids: _containers.RepeatedScalarFieldContainer[str]
    use_learning: bool
    metadata: _containers.ScalarMap[str, str]
    tags: _containers.RepeatedScalarFieldContainer[str]
    session_id: str
    user_id: str
    def __init__(self, problem_description: _Optional[str] = ..., category: _Optional[str] = ..., domain: _Optional[str] = ..., context: _Optional[_Mapping[str, str]] = ..., objectives: _Optional[_Iterable[str]] = ..., constraints: _Optional[_Iterable[str]] = ..., preferences: _Optional[_Iterable[str]] = ..., max_duration: _Optional[float] = ..., max_cost: _Optional[float] = ..., available_tools: _Optional[_Iterable[str]] = ..., available_resources: _Optional[_Iterable[str]] = ..., min_confidence: _Optional[float] = ..., min_feasibility: _Optional[float] = ..., max_difficulty: _Optional[int] = ..., include_alternatives: bool = ..., include_contingencies: bool = ..., risk_analysis: bool = ..., planning_method: _Optional[str] = ..., source_episode_ids: _Optional[_Iterable[str]] = ..., source_principle_ids: _Optional[_Iterable[str]] = ..., use_learning: bool = ..., metadata: _Optional[_Mapping[str, str]] = ..., tags: _Optional[_Iterable[str]] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ...) -> None: ...

class CreatePlanResponse(_message.Message):
    __slots__ = ("plan", "success", "message", "warnings", "planning_time_ms", "planning_metrics", "considered_episodes", "considered_principles", "alternative_plans", "alternative_scores")
    class PlanningMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    class AlternativeScoresEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    PLAN_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    PLANNING_TIME_MS_FIELD_NUMBER: _ClassVar[int]
    PLANNING_METRICS_FIELD_NUMBER: _ClassVar[int]
    CONSIDERED_EPISODES_FIELD_NUMBER: _ClassVar[int]
    CONSIDERED_PRINCIPLES_FIELD_NUMBER: _ClassVar[int]
    ALTERNATIVE_PLANS_FIELD_NUMBER: _ClassVar[int]
    ALTERNATIVE_SCORES_FIELD_NUMBER: _ClassVar[int]
    plan: Plan
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    planning_time_ms: float
    planning_metrics: _containers.ScalarMap[str, float]
    considered_episodes: _containers.RepeatedScalarFieldContainer[str]
    considered_principles: _containers.RepeatedScalarFieldContainer[str]
    alternative_plans: _containers.RepeatedCompositeFieldContainer[Plan]
    alternative_scores: _containers.ScalarMap[str, float]
    def __init__(self, plan: _Optional[_Union[Plan, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., planning_time_ms: _Optional[float] = ..., planning_metrics: _Optional[_Mapping[str, float]] = ..., considered_episodes: _Optional[_Iterable[str]] = ..., considered_principles: _Optional[_Iterable[str]] = ..., alternative_plans: _Optional[_Iterable[_Union[Plan, _Mapping]]] = ..., alternative_scores: _Optional[_Mapping[str, float]] = ...) -> None: ...

class GetPlanRequest(_message.Message):
    __slots__ = ("plan_id", "include_subtasks", "include_dependencies", "include_feedback", "include_alternatives")
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SUBTASKS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_FEEDBACK_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_ALTERNATIVES_FIELD_NUMBER: _ClassVar[int]
    plan_id: str
    include_subtasks: bool
    include_dependencies: bool
    include_feedback: bool
    include_alternatives: bool
    def __init__(self, plan_id: _Optional[str] = ..., include_subtasks: bool = ..., include_dependencies: bool = ..., include_feedback: bool = ..., include_alternatives: bool = ...) -> None: ...

class GetPlanResponse(_message.Message):
    __slots__ = ("plan", "success", "message")
    PLAN_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    plan: Plan
    success: bool
    message: str
    def __init__(self, plan: _Optional[_Union[Plan, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class UpdatePlanRequest(_message.Message):
    __slots__ = ("plan_id", "title", "description", "strategy", "confidence", "feasibility", "tags", "metadata", "subtask_updates", "subtasks_to_add", "subtasks_to_remove", "update_timestamp", "validate_dependencies", "recalculate_metrics")
    class MetadataEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    STRATEGY_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    FEASIBILITY_FIELD_NUMBER: _ClassVar[int]
    TAGS_FIELD_NUMBER: _ClassVar[int]
    METADATA_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_UPDATES_FIELD_NUMBER: _ClassVar[int]
    SUBTASKS_TO_ADD_FIELD_NUMBER: _ClassVar[int]
    SUBTASKS_TO_REMOVE_FIELD_NUMBER: _ClassVar[int]
    UPDATE_TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_DEPENDENCIES_FIELD_NUMBER: _ClassVar[int]
    RECALCULATE_METRICS_FIELD_NUMBER: _ClassVar[int]
    plan_id: str
    title: str
    description: str
    strategy: str
    confidence: float
    feasibility: float
    tags: _containers.RepeatedScalarFieldContainer[str]
    metadata: _containers.ScalarMap[str, str]
    subtask_updates: _containers.RepeatedCompositeFieldContainer[SubTaskUpdate]
    subtasks_to_add: _containers.RepeatedScalarFieldContainer[str]
    subtasks_to_remove: _containers.RepeatedScalarFieldContainer[str]
    update_timestamp: bool
    validate_dependencies: bool
    recalculate_metrics: bool
    def __init__(self, plan_id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., strategy: _Optional[str] = ..., confidence: _Optional[float] = ..., feasibility: _Optional[float] = ..., tags: _Optional[_Iterable[str]] = ..., metadata: _Optional[_Mapping[str, str]] = ..., subtask_updates: _Optional[_Iterable[_Union[SubTaskUpdate, _Mapping]]] = ..., subtasks_to_add: _Optional[_Iterable[str]] = ..., subtasks_to_remove: _Optional[_Iterable[str]] = ..., update_timestamp: bool = ..., validate_dependencies: bool = ..., recalculate_metrics: bool = ...) -> None: ...

class SubTaskUpdate(_message.Message):
    __slots__ = ("subtask_id", "title", "description", "action", "parameters", "confidence", "estimated_duration")
    class ParametersEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    TITLE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    ACTION_FIELD_NUMBER: _ClassVar[int]
    PARAMETERS_FIELD_NUMBER: _ClassVar[int]
    CONFIDENCE_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_DURATION_FIELD_NUMBER: _ClassVar[int]
    subtask_id: str
    title: str
    description: str
    action: str
    parameters: _containers.ScalarMap[str, str]
    confidence: float
    estimated_duration: float
    def __init__(self, subtask_id: _Optional[str] = ..., title: _Optional[str] = ..., description: _Optional[str] = ..., action: _Optional[str] = ..., parameters: _Optional[_Mapping[str, str]] = ..., confidence: _Optional[float] = ..., estimated_duration: _Optional[float] = ...) -> None: ...

class UpdatePlanResponse(_message.Message):
    __slots__ = ("updated_plan", "success", "message", "warnings", "updated_metrics")
    class UpdatedMetricsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    UPDATED_PLAN_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    UPDATED_METRICS_FIELD_NUMBER: _ClassVar[int]
    updated_plan: Plan
    success: bool
    message: str
    warnings: _containers.RepeatedScalarFieldContainer[str]
    updated_metrics: _containers.ScalarMap[str, float]
    def __init__(self, updated_plan: _Optional[_Union[Plan, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ..., warnings: _Optional[_Iterable[str]] = ..., updated_metrics: _Optional[_Mapping[str, float]] = ...) -> None: ...

class ExecutePlanRequest(_message.Message):
    __slots__ = ("plan_id", "mode", "subtasks_to_execute", "validate_before_execution", "enable_monitoring", "allow_parallel_execution", "max_parallel_subtasks", "error_handling", "max_retries", "retry_delay", "execution_context", "session_id", "user_id", "collect_metrics", "enable_logging", "metrics_to_track")
    class ExecutionContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    MODE_FIELD_NUMBER: _ClassVar[int]
    SUBTASKS_TO_EXECUTE_FIELD_NUMBER: _ClassVar[int]
    VALIDATE_BEFORE_EXECUTION_FIELD_NUMBER: _ClassVar[int]
    ENABLE_MONITORING_FIELD_NUMBER: _ClassVar[int]
    ALLOW_PARALLEL_EXECUTION_FIELD_NUMBER: _ClassVar[int]
    MAX_PARALLEL_SUBTASKS_FIELD_NUMBER: _ClassVar[int]
    ERROR_HANDLING_FIELD_NUMBER: _ClassVar[int]
    MAX_RETRIES_FIELD_NUMBER: _ClassVar[int]
    RETRY_DELAY_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_CONTEXT_FIELD_NUMBER: _ClassVar[int]
    SESSION_ID_FIELD_NUMBER: _ClassVar[int]
    USER_ID_FIELD_NUMBER: _ClassVar[int]
    COLLECT_METRICS_FIELD_NUMBER: _ClassVar[int]
    ENABLE_LOGGING_FIELD_NUMBER: _ClassVar[int]
    METRICS_TO_TRACK_FIELD_NUMBER: _ClassVar[int]
    plan_id: str
    mode: ExecutionMode
    subtasks_to_execute: _containers.RepeatedScalarFieldContainer[str]
    validate_before_execution: bool
    enable_monitoring: bool
    allow_parallel_execution: bool
    max_parallel_subtasks: int
    error_handling: ErrorHandlingMode
    max_retries: int
    retry_delay: float
    execution_context: _containers.ScalarMap[str, str]
    session_id: str
    user_id: str
    collect_metrics: bool
    enable_logging: bool
    metrics_to_track: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, plan_id: _Optional[str] = ..., mode: _Optional[_Union[ExecutionMode, str]] = ..., subtasks_to_execute: _Optional[_Iterable[str]] = ..., validate_before_execution: bool = ..., enable_monitoring: bool = ..., allow_parallel_execution: bool = ..., max_parallel_subtasks: _Optional[int] = ..., error_handling: _Optional[_Union[ErrorHandlingMode, str]] = ..., max_retries: _Optional[int] = ..., retry_delay: _Optional[float] = ..., execution_context: _Optional[_Mapping[str, str]] = ..., session_id: _Optional[str] = ..., user_id: _Optional[str] = ..., collect_metrics: bool = ..., enable_logging: bool = ..., metrics_to_track: _Optional[_Iterable[str]] = ...) -> None: ...

class ExecutePlanResponse(_message.Message):
    __slots__ = ("execution_id", "success", "message", "plan_status", "subtask_statuses", "started_at", "estimated_completion", "monitoring_url", "available_metrics", "execution_context")
    class ExecutionContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    EXECUTION_ID_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    PLAN_STATUS_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_STATUSES_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COMPLETION_FIELD_NUMBER: _ClassVar[int]
    MONITORING_URL_FIELD_NUMBER: _ClassVar[int]
    AVAILABLE_METRICS_FIELD_NUMBER: _ClassVar[int]
    EXECUTION_CONTEXT_FIELD_NUMBER: _ClassVar[int]
    execution_id: str
    success: bool
    message: str
    plan_status: PlanStatus
    subtask_statuses: _containers.RepeatedCompositeFieldContainer[SubTaskStatus]
    started_at: _timestamp_pb2.Timestamp
    estimated_completion: _timestamp_pb2.Timestamp
    monitoring_url: str
    available_metrics: _containers.RepeatedScalarFieldContainer[str]
    execution_context: _containers.ScalarMap[str, str]
    def __init__(self, execution_id: _Optional[str] = ..., success: bool = ..., message: _Optional[str] = ..., plan_status: _Optional[_Union[PlanStatus, str]] = ..., subtask_statuses: _Optional[_Iterable[_Union[SubTaskStatus, _Mapping]]] = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., estimated_completion: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., monitoring_url: _Optional[str] = ..., available_metrics: _Optional[_Iterable[str]] = ..., execution_context: _Optional[_Mapping[str, str]] = ...) -> None: ...

class SubTaskStatus(_message.Message):
    __slots__ = ("subtask_id", "status", "progress", "started_at", "estimated_completion", "current_action", "completed_steps", "remaining_steps", "status_message", "current_results")
    class CurrentResultsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    PROGRESS_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    ESTIMATED_COMPLETION_FIELD_NUMBER: _ClassVar[int]
    CURRENT_ACTION_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_STEPS_FIELD_NUMBER: _ClassVar[int]
    REMAINING_STEPS_FIELD_NUMBER: _ClassVar[int]
    STATUS_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    CURRENT_RESULTS_FIELD_NUMBER: _ClassVar[int]
    subtask_id: str
    status: TaskStatus
    progress: float
    started_at: _timestamp_pb2.Timestamp
    estimated_completion: _timestamp_pb2.Timestamp
    current_action: str
    completed_steps: _containers.RepeatedScalarFieldContainer[str]
    remaining_steps: _containers.RepeatedScalarFieldContainer[str]
    status_message: str
    current_results: _containers.ScalarMap[str, str]
    def __init__(self, subtask_id: _Optional[str] = ..., status: _Optional[_Union[TaskStatus, str]] = ..., progress: _Optional[float] = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., estimated_completion: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., current_action: _Optional[str] = ..., completed_steps: _Optional[_Iterable[str]] = ..., remaining_steps: _Optional[_Iterable[str]] = ..., status_message: _Optional[str] = ..., current_results: _Optional[_Mapping[str, str]] = ...) -> None: ...

class GetPlanExecutionRequest(_message.Message):
    __slots__ = ("execution_id", "include_subtask_details", "include_performance_metrics", "include_logs")
    EXECUTION_ID_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_SUBTASK_DETAILS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    INCLUDE_LOGS_FIELD_NUMBER: _ClassVar[int]
    execution_id: str
    include_subtask_details: bool
    include_performance_metrics: bool
    include_logs: bool
    def __init__(self, execution_id: _Optional[str] = ..., include_subtask_details: bool = ..., include_performance_metrics: bool = ..., include_logs: bool = ...) -> None: ...

class GetPlanExecutionResponse(_message.Message):
    __slots__ = ("execution", "success", "message")
    EXECUTION_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    execution: PlanExecution
    success: bool
    message: str
    def __init__(self, execution: _Optional[_Union[PlanExecution, _Mapping]] = ..., success: bool = ..., message: _Optional[str] = ...) -> None: ...

class PlanExecution(_message.Message):
    __slots__ = ("execution_id", "plan_id", "mode", "status", "started_at", "completed_at", "total_duration", "success", "subtask_executions", "final_results", "generated_artifacts", "performance_metrics", "performance_issues", "errors", "warnings", "failure_reason", "resource_usage", "tools_used", "total_cost")
    class FinalResultsEntry(_message.Message):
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
    class ResourceUsageEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    EXECUTION_ID_FIELD_NUMBER: _ClassVar[int]
    PLAN_ID_FIELD_NUMBER: _ClassVar[int]
    MODE_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    TOTAL_DURATION_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_EXECUTIONS_FIELD_NUMBER: _ClassVar[int]
    FINAL_RESULTS_FIELD_NUMBER: _ClassVar[int]
    GENERATED_ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_METRICS_FIELD_NUMBER: _ClassVar[int]
    PERFORMANCE_ISSUES_FIELD_NUMBER: _ClassVar[int]
    ERRORS_FIELD_NUMBER: _ClassVar[int]
    WARNINGS_FIELD_NUMBER: _ClassVar[int]
    FAILURE_REASON_FIELD_NUMBER: _ClassVar[int]
    RESOURCE_USAGE_FIELD_NUMBER: _ClassVar[int]
    TOOLS_USED_FIELD_NUMBER: _ClassVar[int]
    TOTAL_COST_FIELD_NUMBER: _ClassVar[int]
    execution_id: str
    plan_id: str
    mode: ExecutionMode
    status: PlanStatus
    started_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    total_duration: float
    success: bool
    subtask_executions: _containers.RepeatedCompositeFieldContainer[SubTaskExecution]
    final_results: _containers.ScalarMap[str, str]
    generated_artifacts: _containers.RepeatedScalarFieldContainer[str]
    performance_metrics: _containers.ScalarMap[str, float]
    performance_issues: _containers.RepeatedCompositeFieldContainer[PerformanceIssue]
    errors: _containers.RepeatedCompositeFieldContainer[ExecutionError]
    warnings: _containers.RepeatedScalarFieldContainer[str]
    failure_reason: str
    resource_usage: _containers.ScalarMap[str, float]
    tools_used: _containers.RepeatedScalarFieldContainer[str]
    total_cost: float
    def __init__(self, execution_id: _Optional[str] = ..., plan_id: _Optional[str] = ..., mode: _Optional[_Union[ExecutionMode, str]] = ..., status: _Optional[_Union[PlanStatus, str]] = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., total_duration: _Optional[float] = ..., success: bool = ..., subtask_executions: _Optional[_Iterable[_Union[SubTaskExecution, _Mapping]]] = ..., final_results: _Optional[_Mapping[str, str]] = ..., generated_artifacts: _Optional[_Iterable[str]] = ..., performance_metrics: _Optional[_Mapping[str, float]] = ..., performance_issues: _Optional[_Iterable[_Union[PerformanceIssue, _Mapping]]] = ..., errors: _Optional[_Iterable[_Union[ExecutionError, _Mapping]]] = ..., warnings: _Optional[_Iterable[str]] = ..., failure_reason: _Optional[str] = ..., resource_usage: _Optional[_Mapping[str, float]] = ..., tools_used: _Optional[_Iterable[str]] = ..., total_cost: _Optional[float] = ...) -> None: ...

class SubTaskExecution(_message.Message):
    __slots__ = ("subtask_id", "status", "started_at", "completed_at", "duration", "success", "retry_count", "results", "artifacts", "error_message")
    class ResultsEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    STARTED_AT_FIELD_NUMBER: _ClassVar[int]
    COMPLETED_AT_FIELD_NUMBER: _ClassVar[int]
    DURATION_FIELD_NUMBER: _ClassVar[int]
    SUCCESS_FIELD_NUMBER: _ClassVar[int]
    RETRY_COUNT_FIELD_NUMBER: _ClassVar[int]
    RESULTS_FIELD_NUMBER: _ClassVar[int]
    ARTIFACTS_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    subtask_id: str
    status: TaskStatus
    started_at: _timestamp_pb2.Timestamp
    completed_at: _timestamp_pb2.Timestamp
    duration: float
    success: bool
    retry_count: int
    results: _containers.ScalarMap[str, str]
    artifacts: _containers.RepeatedScalarFieldContainer[str]
    error_message: str
    def __init__(self, subtask_id: _Optional[str] = ..., status: _Optional[_Union[TaskStatus, str]] = ..., started_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., completed_at: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., duration: _Optional[float] = ..., success: bool = ..., retry_count: _Optional[int] = ..., results: _Optional[_Mapping[str, str]] = ..., artifacts: _Optional[_Iterable[str]] = ..., error_message: _Optional[str] = ...) -> None: ...

class PerformanceIssue(_message.Message):
    __slots__ = ("type", "description", "impact", "affected_component", "suggested_fixes")
    TYPE_FIELD_NUMBER: _ClassVar[int]
    DESCRIPTION_FIELD_NUMBER: _ClassVar[int]
    IMPACT_FIELD_NUMBER: _ClassVar[int]
    AFFECTED_COMPONENT_FIELD_NUMBER: _ClassVar[int]
    SUGGESTED_FIXES_FIELD_NUMBER: _ClassVar[int]
    type: str
    description: str
    impact: float
    affected_component: str
    suggested_fixes: _containers.RepeatedScalarFieldContainer[str]
    def __init__(self, type: _Optional[str] = ..., description: _Optional[str] = ..., impact: _Optional[float] = ..., affected_component: _Optional[str] = ..., suggested_fixes: _Optional[_Iterable[str]] = ...) -> None: ...

class ExecutionError(_message.Message):
    __slots__ = ("error_code", "error_message", "subtask_id", "timestamp", "error_stack", "context", "recovered", "recovery_method")
    class ContextEntry(_message.Message):
        __slots__ = ("key", "value")
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: str
        def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...
    ERROR_CODE_FIELD_NUMBER: _ClassVar[int]
    ERROR_MESSAGE_FIELD_NUMBER: _ClassVar[int]
    SUBTASK_ID_FIELD_NUMBER: _ClassVar[int]
    TIMESTAMP_FIELD_NUMBER: _ClassVar[int]
    ERROR_STACK_FIELD_NUMBER: _ClassVar[int]
    CONTEXT_FIELD_NUMBER: _ClassVar[int]
    RECOVERED_FIELD_NUMBER: _ClassVar[int]
    RECOVERY_METHOD_FIELD_NUMBER: _ClassVar[int]
    error_code: str
    error_message: str
    subtask_id: str
    timestamp: _timestamp_pb2.Timestamp
    error_stack: _containers.RepeatedScalarFieldContainer[str]
    context: _containers.ScalarMap[str, str]
    recovered: bool
    recovery_method: str
    def __init__(self, error_code: _Optional[str] = ..., error_message: _Optional[str] = ..., subtask_id: _Optional[str] = ..., timestamp: _Optional[_Union[datetime.datetime, _timestamp_pb2.Timestamp, _Mapping]] = ..., error_stack: _Optional[_Iterable[str]] = ..., context: _Optional[_Mapping[str, str]] = ..., recovered: bool = ..., recovery_method: _Optional[str] = ...) -> None: ...
