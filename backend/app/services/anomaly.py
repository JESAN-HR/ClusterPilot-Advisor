import pandas as pd
from sklearn.ensemble import IsolationForest


class GPUAnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self.is_trained = False

    def train(self, historical_df: pd.DataFrame):
        features = historical_df[["utilization_pct", "power_watts", "temperature_c", "queue_wait_s"]]
        self.model.fit(features)
        self.is_trained = True

    def detect(self, df: pd.DataFrame):
        if not self.is_trained:
            raise RuntimeError("Anomaly detector is not trained.")

        features = df[["utilization_pct", "power_watts", "temperature_c", "queue_wait_s"]]
        predictions = self.model.predict(features)
        scores = self.model.decision_function(features)

        result = df.copy()
        result["is_anomaly"] = predictions == -1
        result["anomaly_score"] = scores
        return result[result["is_anomaly"]].sort_values("anomaly_score")
