from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class GPUUsageRecord(Base):
    __tablename__ = "gpu_usage_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, index=True)
    gpu_id: Mapped[str] = mapped_column(String(50), index=True)
    model_name: Mapped[str] = mapped_column(String(100))
    memory_total_gb: Mapped[float] = mapped_column(Float)
    memory_used_gb: Mapped[float] = mapped_column(Float)
    utilization_pct: Mapped[float] = mapped_column(Float)
    power_watts: Mapped[float] = mapped_column(Float)
    temperature_c: Mapped[float] = mapped_column(Float)
    queue_wait_s: Mapped[float] = mapped_column(Float)
    job_type: Mapped[str] = mapped_column(String(50))
