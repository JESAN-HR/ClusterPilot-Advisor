from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

from ..config import settings


GPU_CATALOG = [
    {"gpu_id": "gpu-01", "model_name": "NVIDIA A100", "memory_total_gb": 80.0},
    {"gpu_id": "gpu-02", "model_name": "NVIDIA A100", "memory_total_gb": 80.0},
    {"gpu_id": "gpu-03", "model_name": "NVIDIA L40S", "memory_total_gb": 48.0},
    {"gpu_id": "gpu-04", "model_name": "NVIDIA L40S", "memory_total_gb": 48.0},
    {"gpu_id": "gpu-05", "model_name": "NVIDIA T4", "memory_total_gb": 16.0},
    {"gpu_id": "gpu-06", "model_name": "NVIDIA T4", "memory_total_gb": 16.0},
]

JOB_TYPES = ["training", "inference", "data_preprocessing", "fine_tuning"]


def generate_historical_usage(rows: int | None = None) -> pd.DataFrame:
    rows = rows or settings.history_rows
    rng = np.random.default_rng(settings.random_state)

    now = datetime.now(timezone.utc)
    records = []

    for idx in range(rows):
        gpu = GPU_CATALOG[idx % len(GPU_CATALOG)]
        minutes_ago = rows - idx
        timestamp = now - timedelta(minutes=minutes_ago)

        base_util = {
            "NVIDIA A100": rng.normal(72, 14),
            "NVIDIA L40S": rng.normal(62, 16),
            "NVIDIA T4": rng.normal(48, 18),
        }[gpu["model_name"]]
        utilization = float(np.clip(base_util, 2, 100))

        memory_used = float(np.clip((utilization / 100.0) * gpu["memory_total_gb"] + rng.normal(0, 2), 0.5, gpu["memory_total_gb"]))
        power = float(np.clip(90 + utilization * 3 + rng.normal(0, 18), 60, 460))
        temp = float(np.clip(30 + utilization * 0.5 + rng.normal(0, 3), 28, 93))
        queue_wait = float(np.clip(8 + utilization * 2 + rng.normal(0, 30), 0, 1200))

        job_type = JOB_TYPES[idx % len(JOB_TYPES)]

        if rng.random() < 0.025:
            utilization = float(np.clip(utilization + rng.normal(35, 10), 0, 100))
            power = float(np.clip(power + rng.normal(95, 22), 0, 500))
            temp = float(np.clip(temp + rng.normal(10, 2), 0, 100))

        records.append(
            {
                "timestamp": timestamp,
                "gpu_id": gpu["gpu_id"],
                "model_name": gpu["model_name"],
                "memory_total_gb": gpu["memory_total_gb"],
                "memory_used_gb": memory_used,
                "utilization_pct": utilization,
                "power_watts": power,
                "temperature_c": temp,
                "queue_wait_s": queue_wait,
                "job_type": job_type,
            }
        )

    return pd.DataFrame(records)
