import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from .data_generator import GPU_CATALOG


PRIORITY_MAP = {"low": 0, "medium": 1, "high": 2}
JOB_TYPE_MAP = {"training": 0, "inference": 1, "data_preprocessing": 2, "fine_tuning": 3}
GPU_MODEL_MAP = {"NVIDIA A100": 0, "NVIDIA L40S": 1, "NVIDIA T4": 2}


class GPUSchedulerRecommender:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=120, random_state=42)
        self.is_trained = False

    def _prepare_training_data(self, df: pd.DataFrame):
        train_df = df.copy()
        train_df["gpu_model_encoded"] = train_df["model_name"].map(GPU_MODEL_MAP)
        train_df["job_type_encoded"] = train_df["job_type"].map(JOB_TYPE_MAP)

        train_df["score"] = (
            100
            - (train_df["utilization_pct"] * 0.35)
            - ((train_df["memory_used_gb"] / train_df["memory_total_gb"]) * 40)
            - (train_df["queue_wait_s"] / 60 * 0.7)
            - (train_df["temperature_c"] * 0.15)
        ).clip(0, 100)

        features = train_df[
            [
                "memory_total_gb",
                "memory_used_gb",
                "utilization_pct",
                "power_watts",
                "temperature_c",
                "queue_wait_s",
                "gpu_model_encoded",
                "job_type_encoded",
            ]
        ]
        target = train_df["score"]
        return features, target

    def train(self, historical_df: pd.DataFrame):
        features, target = self._prepare_training_data(historical_df)
        self.model.fit(features, target)
        self.is_trained = True

    def recommend(self, latest_gpu_df: pd.DataFrame, job_request: dict):
        if not self.is_trained:
            raise RuntimeError("Recommender model is not trained.")

        candidates = []
        priority_boost = PRIORITY_MAP[job_request["priority"]] * 2.5

        for gpu in GPU_CATALOG:
            row = latest_gpu_df[latest_gpu_df["gpu_id"] == gpu["gpu_id"]].iloc[0]
            if row["memory_total_gb"] - row["memory_used_gb"] < job_request["required_memory_gb"]:
                continue

            feature_row = pd.DataFrame(
                [
                    {
                        "memory_total_gb": row["memory_total_gb"],
                        "memory_used_gb": row["memory_used_gb"],
                        "utilization_pct": row["utilization_pct"],
                        "power_watts": row["power_watts"],
                        "temperature_c": row["temperature_c"],
                        "queue_wait_s": row["queue_wait_s"],
                        "gpu_model_encoded": GPU_MODEL_MAP[row["model_name"]],
                        "job_type_encoded": JOB_TYPE_MAP[job_request["job_type"]],
                    }
                ]
            )

            model_score = float(self.model.predict(feature_row)[0])
            fit_score = max(0.0, 100 - abs(job_request["expected_gpu_utilization"] - row["utilization_pct"])) * 0.15
            predicted_score = max(0.0, min(100.0, model_score + fit_score + priority_boost))

            candidates.append(
                {
                    "gpu_id": row["gpu_id"],
                    "model_name": row["model_name"],
                    "predicted_score": round(predicted_score, 2),
                    "reason": f"Available memory {round(row['memory_total_gb'] - row['memory_used_gb'], 2)} GB with current utilization {round(row['utilization_pct'], 2)}%.",
                }
            )

        return sorted(candidates, key=lambda item: item["predicted_score"], reverse=True)
