import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from 'recharts';

export default function InsightsPanel({ idle, anomalies, history, trustProof }) {
  return (
    <div className="two-col">
      <div className="card">
        <h2>Recommendation Trust and Proof</h2>
        {!trustProof ? (
          <p>Trust metrics are not available yet.</p>
        ) : (
          <>
            <p>
              Accuracy score: <strong>{trustProof.outcome_check.accuracy_score.toFixed(1)}</strong> ({trustProof.outcome_check.evaluated_jobs} simulated jobs)
            </p>
            <ul>
              <li>
                Advisor utilization: {trustProof.baseline_comparison.advisor.average_gpu_utilization_pct.toFixed(1)}%, idle time:{' '}
                {trustProof.baseline_comparison.advisor.idle_time_pct.toFixed(1)}%
              </li>
              <li>
                First-free utilization: {trustProof.baseline_comparison.first_free.average_gpu_utilization_pct.toFixed(1)}%, idle time:{' '}
                {trustProof.baseline_comparison.first_free.idle_time_pct.toFixed(1)}%
              </li>
              <li>
                Improvement: +{trustProof.baseline_comparison.utilization_gain_pct_points.toFixed(1)} utilization points,{' '}
                {trustProof.baseline_comparison.idle_time_reduction_pct_points.toFixed(1)} idle-time points reduced
              </li>
            </ul>
            <h3>Reason cards</h3>
            <ul>
              {trustProof.reason_cards.slice(0, 4).map((card) => (
                <li key={`${card.gpu_id}-${card.predicted_score}`}>
                  {card.gpu_id} ({card.model_name}): {card.top_reasons.slice(0, 2).join(' + ')}
                </li>
              ))}
            </ul>
          </>
        )}
      </div>

      <div className="card">
        <h2>Idle GPU Detection</h2>
        {idle.length === 0 ? (
          <p>No idle GPUs detected right now.</p>
        ) : (
          <ul>
            {idle.map((gpu) => (
              <li key={gpu.gpu_id}>
                {gpu.gpu_id}: {gpu.utilization_pct.toFixed(1)}% utilization, {gpu.memory_used_gb.toFixed(1)} GB used
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="card">
        <h2>Anomaly Detection</h2>
        {anomalies.length === 0 ? (
          <p>No anomalies in current sample window.</p>
        ) : (
          <ul>
            {anomalies.slice(0, 10).map((anomaly, idx) => (
              <li key={`${anomaly.gpu_id}-${idx}`}>
                {anomaly.gpu_id}: util {anomaly.utilization_pct.toFixed(1)}%, temp {anomaly.temperature_c.toFixed(1)}°C
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="card full-width">
        <h2>Historical Utilization Trend (gpu-01)</h2>
        <div style={{ height: 260 }}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={history}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="timestamp" tick={false} />
              <YAxis />
              <Tooltip />
              <Line dataKey="utilization_pct" stroke="#4f46e5" dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
