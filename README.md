# ClusterPilot Advisor

ClusterPilot Advisor is an AI-powered **GPU scheduling recommendation system** that helps cluster administrators decide where to place incoming AI workloads.  
It does not replace existing schedulers. It acts as an intelligent recommendation layer by analyzing GPU utilization patterns and highlighting efficiency opportunities.

---

## 1) What this project solves

GPU clusters are expensive, and traditional schedulers usually focus on immediate resource availability. This can lead to:

- Idle GPUs while jobs are queued
- Uneven GPU usage across the cluster
- Higher infrastructure costs
- Limited decision support for admins

ClusterPilot Advisor addresses this by providing:

- Ranked GPU recommendations for incoming jobs
- Idle GPU detection
- Abnormal usage detection
- Historical utilization insights in a dashboard

---

## 2) Solution architecture

### Backend (FastAPI + ML)
- Receives workload requirements
- Loads historical GPU metrics
- Trains models for scheduling score prediction and anomaly detection
- Exposes API endpoints for dashboard and recommendation requests

### Frontend (React)
- Authenticated dashboard
- GPU status table
- Recommendation request form
- Idle/anomaly insight panels
- Historical utilization chart

### Data layer
- SQLAlchemy ORM
- Supports SQLite (default) and PostgreSQL (Docker Compose setup included)

### Deployment
- Dockerized backend and frontend
- Docker Compose with PostgreSQL

---

## 3) Technology used

- **Languages:** Python, JavaScript
- **Backend:** FastAPI, SQLAlchemy, Uvicorn
- **ML/Data:** Scikit-learn, Pandas, NumPy
- **Frontend:** React, Vite, Recharts, Axios
- **Database:** PostgreSQL (plus SQLite local default)
- **Infra:** Docker, Docker Compose
- **Security:** JWT authentication + RBAC (admin/viewer roles)

---

## 4) Dataset used for training

This prototype uses a **synthetic historical GPU utilization dataset generated at startup**.

### Why synthetic data?
For hackathon-stage development, real Prometheus/exporter data may not always be available. Synthetic data allows:
- End-to-end development
- Model training and evaluation flow validation
- UI and API integration testing

### Dataset fields
Each row includes:
- `timestamp`
- `gpu_id`, `model_name`
- `memory_total_gb`, `memory_used_gb`
- `utilization_pct`
- `power_watts`
- `temperature_c`
- `queue_wait_s`
- `job_type`

### ML models
1. **Scheduling recommendation model**
   - Algorithm: `RandomForestRegressor`
   - Learns a suitability score from historical resource behavior
2. **Abnormal usage detector**
   - Algorithm: `IsolationForest`
   - Flags unusual utilization/power/temperature/queue patterns

> In production, replace synthetic generation with real monitoring ingestion (Prometheus, DCGM exporter, scheduler logs).

---

## 5) Project structure

```text
psychic-octo-guide/
├── backend/
│   ├── app/
│   │   ├── services/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── security.py
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── api.js
│   │   ├── App.jsx
│   │   └── styles.css
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 6) How the project works

### Step A: Startup
- Backend generates synthetic historical records
- Records are inserted into DB
- Recommender and anomaly models are trained

### Step B: Authentication
- User logs in (`admin/admin123` or `viewer/viewer123`)
- Backend issues JWT token
- Role-based authorization is applied:
  - `admin`: can request recommendations
  - `viewer`: read-only metrics/insights

### Step C: Recommendation flow
1. Admin submits workload requirements (memory, expected utilization, duration, priority, job type)
2. Backend checks current per-GPU state
3. Model predicts suitability score for each eligible GPU
4. API returns ranked recommendations with reasoning

### Step D: Insight flow
- Idle GPU endpoint: detects low-utilization low-memory GPUs
- Anomaly endpoint: runs IsolationForest on latest sample window
- History endpoint: returns trend points for charts

---

## 7) API endpoints

- `GET /health`
- `POST /api/auth/login`
- `GET /api/gpus`
- `POST /api/recommendations` (admin only)
- `GET /api/insights/idle`
- `GET /api/insights/anomalies`
- `GET /api/insights/history?gpu_id=gpu-01`
- `GET /api/meta`

---

## 8) Run locally (without Docker)

## Prerequisites
- Python 3.11+
- Node.js 20+

### Backend
```bash
cd /home/runner/work/psychic-octo-guide/psychic-octo-guide/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
Open another terminal:
```bash
cd /home/runner/work/psychic-octo-guide/psychic-octo-guide/frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

Open: `http://localhost:5173`

---

## 9) Run with Docker Compose

From repository root:

```bash
cd /home/runner/work/psychic-octo-guide/psychic-octo-guide
docker compose up --build
```

Services:
- Frontend: `http://localhost:5173`
- Backend API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`

---

## 10) Default demo credentials

- **Admin**: `admin / admin123`
- **Viewer**: `viewer / viewer123`

> Change credentials and JWT secret before production usage.

---

## 11) How to update on event day (given a new problem statement)

Use this workflow to quickly adapt your prototype:

1. **Map new requirement to module**
   - Scheduling logic → `backend/app/services/recommender.py`
   - New metrics/data source → `backend/app/services/data_generator.py` (or ingestion module)
   - Security/policy → `backend/app/security.py`
   - New dashboard insight → `frontend/src/components/`

2. **Adjust data schema**
   - Add fields to model/schema for new constraints (e.g., energy/carbon/cost)

3. **Retrain/retune models**
   - Update feature set and scoring logic
   - Retrain at startup or via a retrain endpoint

4. **Expose new API endpoints**
   - Add focused endpoints for each new requirement

5. **Update dashboard views**
   - Surface new insight/recommendation explanation clearly

6. **Validate demo path**
   - Login → view status → submit workload → show recommendation + rationale → show anomaly/idle insights

This keeps your update minimal, structured, and aligned with changing event prompts.

---

## 12) Future improvements

- Prometheus/DCGM live data ingestion
- Multi-cluster support
- Carbon-aware placement scoring
- Auto-scheduler handoff integrations (Kubernetes/Slurm)
- Advanced model explainability and LLM ops assistant

---

## 13) Notes

This is a practical prototype focused on **intelligent recommendations** and **decision support** for GPU administrators. It is designed to be extensible for real cluster environments.
