from contextlib import asynccontextmanager
from datetime import datetime, timezone

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, engine, get_db
from .models import GPUUsageRecord
from .schemas import (
    AnomalyRecord,
    GPUStatus,
    HistoryPoint,
    IdleGPU,
    JobRequest,
    LoginRequest,
    RecommendationResponse,
    TrustProofResponse,
    TokenResponse,
)
from .security import authenticate_user, create_access_token, get_current_user, require_admin
from .services.anomaly import GPUAnomalyDetector
from .services.data_generator import generate_historical_usage
from .services.recommender import GPUSchedulerRecommender
from .services.recommendation_trust_and_proof import RecommendationTrustAndProof


historical_df: pd.DataFrame | None = None
recommender = GPUSchedulerRecommender()
anomaly_detector = GPUAnomalyDetector()
trust_and_proof = RecommendationTrustAndProof(recommender=recommender, random_state=settings.random_state)


@asynccontextmanager
async def lifespan(_: FastAPI):
    global historical_df
    Base.metadata.create_all(bind=engine)

    df = generate_historical_usage(settings.history_rows)
    historical_df = df

    with Session(engine) as db:
        db.query(GPUUsageRecord).delete()
        rows = [GPUUsageRecord(**record) for record in df.to_dict(orient="records")]
        db.add_all(rows)
        db.commit()

    recommender.train(df)
    anomaly_detector.train(df)
    trust_and_proof.initialize(df)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# ADD THIS BLOCK
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ... keep the rest of your routes unchanged ...

@app.get("/health")
def health_check():
    return {"status": "ok", "service": settings.app_name}


@app.post(f"{settings.api_prefix}/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    user = authenticate_user(payload.username, payload.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return TokenResponse(access_token=token)


@app.get(f"{settings.api_prefix}/gpus", response_model=list[GPUStatus])
def list_gpu_status(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    latest_rows = (
        db.execute(select(GPUUsageRecord).order_by(GPUUsageRecord.timestamp.desc()))
        .scalars()
        .all()
    )

    status_by_gpu: dict[str, GPUUsageRecord] = {}
    for row in latest_rows:
        if row.gpu_id not in status_by_gpu:
            status_by_gpu[row.gpu_id] = row

    return [
        GPUStatus(
            gpu_id=row.gpu_id,
            model_name=row.model_name,
            memory_total_gb=row.memory_total_gb,
            memory_used_gb=row.memory_used_gb,
            utilization_pct=row.utilization_pct,
            power_watts=row.power_watts,
            temperature_c=row.temperature_c,
            last_seen=row.timestamp,
        )
        for row in status_by_gpu.values()
    ]


@app.post(f"{settings.api_prefix}/recommendations", response_model=RecommendationResponse)
def get_recommendations(
    payload: JobRequest,
    db: Session = Depends(get_db),
    _=Depends(require_admin),
):
    latest_rows = (
        db.execute(select(GPUUsageRecord).order_by(GPUUsageRecord.timestamp.desc()))
        .scalars()
        .all()
    )

    latest_by_gpu: dict[str, GPUUsageRecord] = {}
    for row in latest_rows:
        if row.gpu_id not in latest_by_gpu:
            latest_by_gpu[row.gpu_id] = row

    latest_df = pd.DataFrame(
        [
            {
                "gpu_id": row.gpu_id,
                "model_name": row.model_name,
                "memory_total_gb": row.memory_total_gb,
                "memory_used_gb": row.memory_used_gb,
                "utilization_pct": row.utilization_pct,
                "power_watts": row.power_watts,
                "temperature_c": row.temperature_c,
                "queue_wait_s": row.queue_wait_s,
            }
            for row in latest_by_gpu.values()
        ]
    )

    results = recommender.recommend(latest_df, payload.model_dump())
    trust_and_proof.record_live_recommendations(results)
    return RecommendationResponse(recommendations=results)


@app.get(f"{settings.api_prefix}/insights/idle", response_model=list[IdleGPU])
def idle_gpus(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    latest_rows = (
        db.execute(select(GPUUsageRecord).order_by(GPUUsageRecord.timestamp.desc()))
        .scalars()
        .all()
    )

    latest_by_gpu: dict[str, GPUUsageRecord] = {}
    for row in latest_rows:
        if row.gpu_id not in latest_by_gpu:
            latest_by_gpu[row.gpu_id] = row

    idle = [
        IdleGPU(gpu_id=row.gpu_id, utilization_pct=row.utilization_pct, memory_used_gb=row.memory_used_gb)
        for row in latest_by_gpu.values()
        if row.utilization_pct < 20 and row.memory_used_gb < (0.25 * row.memory_total_gb)
    ]
    return idle


@app.get(f"{settings.api_prefix}/insights/anomalies", response_model=list[AnomalyRecord])
def anomalies(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    rows = db.execute(select(GPUUsageRecord).order_by(GPUUsageRecord.timestamp.desc()).limit(500)).scalars().all()
    df = pd.DataFrame(
        [
            {
                "timestamp": row.timestamp,
                "gpu_id": row.gpu_id,
                "utilization_pct": row.utilization_pct,
                "power_watts": row.power_watts,
                "temperature_c": row.temperature_c,
                "queue_wait_s": row.queue_wait_s,
            }
            for row in rows
        ]
    )

    result_df = anomaly_detector.detect(df)
    return [
        AnomalyRecord(
            timestamp=row.timestamp,
            gpu_id=row.gpu_id,
            utilization_pct=row.utilization_pct,
            power_watts=row.power_watts,
            temperature_c=row.temperature_c,
            anomaly_score=round(float(row.anomaly_score), 4),
        )
        for row in result_df.itertuples()
    ]


@app.get(f"{settings.api_prefix}/insights/history", response_model=list[HistoryPoint])
def history(
    gpu_id: str,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    rows = (
        db.execute(
            select(GPUUsageRecord)
            .where(GPUUsageRecord.gpu_id == gpu_id)
            .order_by(GPUUsageRecord.timestamp.desc())
            .limit(100)
        )
        .scalars()
        .all()
    )

    if not rows:
        raise HTTPException(status_code=404, detail=f"No records found for {gpu_id}")

    return [
        HistoryPoint(
            timestamp=row.timestamp,
            utilization_pct=row.utilization_pct,
            memory_used_gb=row.memory_used_gb,
            queue_wait_s=row.queue_wait_s,
        )
        for row in reversed(rows)
    ]


@app.get(f"{settings.api_prefix}/meta")
def meta(_: dict = Depends(get_current_user)):
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "history_rows": settings.history_rows,
        "dataset": "Synthetic GPU usage dataset generated at startup",
    }


@app.get(f"{settings.api_prefix}/insights/trust-proof", response_model=TrustProofResponse)
def trust_proof(_: dict = Depends(get_current_user)):
    return trust_and_proof.get_report()
