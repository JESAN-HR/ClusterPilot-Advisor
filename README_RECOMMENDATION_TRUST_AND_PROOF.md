# Recommendation Trust and Proof

## Problem statement addressed
The advisor was recommending GPUs but did not prove that recommendations were reliable, explain choices clearly, or compare against a simple baseline policy.

## What was implemented

### 1) Reason Card (mandatory for each recommendation)
- The recommendation engine now attaches a **top-2 reason card** to every recommendation.
- Reasons are selected from operational signals such as:
  - most free memory
  - lowest load
  - shortest queue wait
  - coolest temperature
- The API never returns a recommendation without reasons.

### 2) Outcome Check (accuracy score)
- A new **Recommendation Trust and Proof** service simulates post-run outcomes using synthetic monitoring and synthetic job history.
- For each advised placement, expected utilization is compared with simulated actual utilization.
- A dashboard-facing **accuracy score** is produced:
  - `accuracy_score = 100 - mean_absolute_error(expected_utilization, actual_utilization)`

### 3) Baseline Compare (first-free vs advisor)
- The same simulated jobs are placed by:
  1. advisor policy (current recommender top choice)
  2. first-free baseline policy
- The module reports:
  - average GPU utilization (%)
  - idle time (%)
  - utilization gain (advisor - first-free)
  - idle-time reduction (first-free - advisor)

## Design approach and why
- **Layered module on top of existing engine:** implemented in `backend/app/services/recommendation_trust_and_proof.py` so core recommendation logic stays reusable.
- **Synthetic-only evaluation path:** matches the requirement to use simulated monitoring and simulated job history for demo readiness.
- **Deterministic simulation:** seeded random behavior keeps outputs stable and easier to present in a live/simulated run.
- **Minimal API surface extension:** added one focused endpoint for dashboard trust/proof metrics.

## How it works end-to-end
1. Backend startup generates synthetic history and trains the recommender.
2. Trust-and-proof module builds a latest GPU snapshot and simulates a shared job set.
3. It evaluates advisor and first-free placements and stores outcome/baseline metrics.
4. Recommendation requests return ranked GPUs with top-2 reasons.
5. Dashboard loads:
   - recommendation reason cards
   - outcome check accuracy
   - baseline comparison metrics

## Files added/updated for this feature
- Added: `backend/app/services/recommendation_trust_and_proof.py`
- Updated: `backend/app/services/recommender.py`
- Updated: `backend/app/schemas.py`
- Updated: `backend/app/main.py`
- Updated: `backend/tests/test_api.py`
- Updated: `frontend/src/App.jsx`
- Updated: `frontend/src/components/RecommendationForm.jsx`
- Updated: `frontend/src/components/InsightsPanel.jsx`

## API additions
- `GET /api/insights/trust-proof`
  - returns `outcome_check`, `baseline_comparison`, and `reason_cards`

## Notes
- Existing `README.md` is unchanged.
- This implementation is demo-focused and ready for live/simulated hackathon presentation.
