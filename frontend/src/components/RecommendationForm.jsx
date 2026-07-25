import { useState } from 'react';
import { api, authHeader } from '../api';

const initialPayload = {
  required_memory_gb: 12,
  expected_gpu_utilization: 65,
  expected_duration_min: 40,
  priority: 'medium',
  job_type: 'training'
};

export default function RecommendationForm({ token, isAdmin }) {
  const [payload, setPayload] = useState(initialPayload);
  const [results, setResults] = useState([]);
  const [message, setMessage] = useState('');

  const update = (field, value) => setPayload((prev) => ({ ...prev, [field]: value }));

  const submit = async (event) => {
    event.preventDefault();
    setMessage('');
    try {
      const { data } = await api.post('/recommendations', payload, authHeader(token));
      setResults(data.recommendations);
      if (!data.recommendations.length) {
        setMessage('No GPU has enough free memory for this workload.');
      }
    } catch {
      setMessage('Recommendation request failed. Admin role is required.');
    }
  };

  return (
    <div className="card">
      <h2>Scheduling Recommendation</h2>
      <p>{isAdmin ? 'Admin mode: you can request recommendations.' : 'Viewer mode: recommendations are disabled.'}</p>
      <form className="grid" onSubmit={submit}>
        <label>
          Required Memory (GB)
          <input type="number" min="1" value={payload.required_memory_gb} onChange={(e) => update('required_memory_gb', Number(e.target.value))} />
        </label>
        <label>
          Expected GPU Utilization %
          <input type="number" min="0" max="100" value={payload.expected_gpu_utilization} onChange={(e) => update('expected_gpu_utilization', Number(e.target.value))} />
        </label>
        <label>
          Expected Duration (min)
          <input type="number" min="1" value={payload.expected_duration_min} onChange={(e) => update('expected_duration_min', Number(e.target.value))} />
        </label>
        <label>
          Priority
          <select value={payload.priority} onChange={(e) => update('priority', e.target.value)}>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </label>
        <label>
          Job Type
          <select value={payload.job_type} onChange={(e) => update('job_type', e.target.value)}>
            <option value="training">Training</option>
            <option value="inference">Inference</option>
            <option value="data_preprocessing">Data Preprocessing</option>
            <option value="fine_tuning">Fine Tuning</option>
          </select>
        </label>
        <button disabled={!isAdmin} type="submit">Get Recommendation</button>
      </form>

      {message && <p className="error">{message}</p>}
      {results.length > 0 && (
        <ul>
          {results.map((item) => (
            <li key={item.gpu_id}>
              <strong>{item.gpu_id}</strong> ({item.model_name}) — score {item.predicted_score}.{' '}
              Reasons: {(item.top_reasons || []).slice(0, 2).join(' + ') || item.reason}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
