import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from 'recharts';

export default function InsightsPanel({ idle, anomalies, history }) {
  return (
    <div className="two-col">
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
