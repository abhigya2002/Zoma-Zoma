from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class MetricType(str, Enum):
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"


class FeedbackType(str, Enum):
    THUMBS_UP = "thumbs_up"
    THUMBS_DOWN = "thumbs_down"
    RATING = "rating"
    RELEVANCE = "relevance"


class EvaluationMetric(BaseModel):
    """Model for evaluation metrics"""
    name: str = Field(..., description="Metric name")
    value: float = Field(..., description="Metric value")
    metric_type: MetricType = Field(..., description="Type of metric")
    timestamp: datetime = Field(default_factory=datetime.now)
    labels: Optional[Dict[str, str]] = Field(default=None, description="Additional labels")


class PerformanceMetric(BaseModel):
    """Model for performance metrics"""
    endpoint: str = Field(..., description="API endpoint")
    response_time_ms: float = Field(..., description="Response time in milliseconds")
    status_code: int = Field(..., description="HTTP status code")
    timestamp: datetime = Field(default_factory=datetime.now)
    user_id: Optional[str] = Field(default=None, description="User identifier")
    request_size: Optional[int] = Field(default=None, description="Request size in bytes")
    response_size: Optional[int] = Field(default=None, description="Response size in bytes")


class LLMMetric(BaseModel):
    """Model for LLM-specific metrics"""
    model_name: str = Field(..., description="LLM model name")
    prompt_tokens: int = Field(..., description="Number of prompt tokens")
    completion_tokens: int = Field(..., description="Number of completion tokens")
    total_tokens: int = Field(..., description="Total tokens used")
    response_time_ms: float = Field(..., description="LLM response time")
    timestamp: datetime = Field(default_factory=datetime.now)
    request_id: Optional[str] = Field(default=None, description="Request identifier")


class UserFeedback(BaseModel):
    """Model for user feedback"""
    recommendation_id: str = Field(..., description="Recommendation identifier")
    user_id: Optional[str] = Field(default=None, description="User identifier")
    feedback_type: FeedbackType = Field(..., description="Type of feedback")
    rating: Optional[float] = Field(default=None, ge=1.0, le=5.0, description="Rating if feedback_type is rating")
    relevance_score: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Relevance score")
    comments: Optional[str] = Field(default=None, max_length=500, description="User comments")
    timestamp: datetime = Field(default_factory=datetime.now)
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")


class EvaluationScenario(BaseModel):
    """Model for evaluation scenarios"""
    scenario_id: str = Field(..., description="Unique scenario identifier")
    name: str = Field(..., description="Scenario name")
    description: str = Field(..., description="Scenario description")
    input_preferences: Dict[str, Any] = Field(..., description="Input preferences for scenario")
    expected_results: Optional[List[str]] = Field(default=None, description="Expected restaurant IDs")
    evaluation_metrics: List[str] = Field(default_factory=list, description="Metrics to evaluate")
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = Field(default=True, description="Whether scenario is active")


class EvaluationResult(BaseModel):
    """Model for evaluation results"""
    scenario_id: str = Field(..., description="Scenario identifier")
    execution_id: str = Field(..., description="Execution identifier")
    metrics: Dict[str, float] = Field(..., description="Evaluation metrics")
    recommendations: List[Dict[str, Any]] = Field(..., description="Generated recommendations")
    execution_time_ms: float = Field(..., description="Execution time in milliseconds")
    timestamp: datetime = Field(default_factory=datetime.now)
    success: bool = Field(default=True, description="Whether evaluation was successful")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")


class SystemHealth(BaseModel):
    """Model for system health status"""
    service_name: str = Field(..., description="Service name")
    status: str = Field(..., description="Health status: healthy, degraded, unhealthy")
    last_check: datetime = Field(default_factory=datetime.now)
    response_time_ms: Optional[float] = Field(default=None, description="Health check response time")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional health details")


class Alert(BaseModel):
    """Model for system alerts"""
    alert_id: str = Field(..., description="Unique alert identifier")
    severity: str = Field(..., description="Alert severity: info, warning, error, critical")
    title: str = Field(..., description="Alert title")
    message: str = Field(..., description="Alert message")
    service: str = Field(..., description="Service name")
    timestamp: datetime = Field(default_factory=datetime.now)
    resolved: bool = Field(default=False, description="Whether alert is resolved")
    resolved_at: Optional[datetime] = Field(default=None, description="When alert was resolved")
