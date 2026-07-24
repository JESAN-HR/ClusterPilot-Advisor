from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class JobRequest(BaseModel):
    required_memory_gb: float = Field(gt=0)
    expected_gpu_utilization: float = Field(ge=0, le=100)
    expected_duration_min: float = Field(gt=0)
    priority: Literal["low", "medium", "high"]
    job_type: Literal["training", "inference", "data_preprocessing", "fine_tuning"]


class RecommendationItem(BaseModel):
    gpu_id: str
    model_name: str
    predicted_score: float
    reason: str


class RecommendationResponse(BaseModel):
    recommendations: list[RecommendationItem]


class GPUStatus(BaseModel):
    gpu_id: str
    model_name: str
    memory_total_gb: float
    memory_used_gb: float
    utilization_pct: float
    power_watts: float
    temperature_c: float
    last_seen: datetime


class IdleGPU(BaseModel):
    gpu_id: str
    utilization_pct: float
    memory_used_gb: float


class AnomalyRecord(BaseModel):
    timestamp: datetime
    gpu_id: str
    utilization_pct: float
    power_watts: float
    temperature_c: float
    anomaly_score: float


class HistoryPoint(BaseModel):
    timestamp: datetime
    utilization_pct: float
    memory_used_gb: float
    queue_wait_s: float
