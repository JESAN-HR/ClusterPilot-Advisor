import { useEffect, useMemo, useState } from 'react';
import { api, authHeader } from './api';
import GpuTable from './components/GpuTable';
import InsightsPanel from './components/InsightsPanel';
import LoginForm from './components/LoginForm';
import RecommendationForm from './components/RecommendationForm';

function decodeRole(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload.role;
  } catch {
    return 'viewer';
  }
}

export default function App() {
  const [token, setToken] = useState('');
  const [username, setUsername] = useState('');
  const [gpus, setGpus] = useState([]);
  const [idle, setIdle] = useState([]);
  const [anomalies, setAnomalies] = useState([]);
  const [history, setHistory] = useState([]);
  const [trustProof, setTrustProof] = useState(null);
  const [error, setError] = useState('');

  const role = useMemo(() => (token ? decodeRole(token) : ''), [token]);

  const loadDashboard = async (authToken) => {
    try {
      const [gpuRes, idleRes, anomalyRes, historyRes, trustRes] = await Promise.all([
        api.get('/gpus', authHeader(authToken)),
        api.get('/insights/idle', authHeader(authToken)),
        api.get('/insights/anomalies', authHeader(authToken)),
        api.get('/insights/history?gpu_id=gpu-01', authHeader(authToken)),
        api.get('/insights/trust-proof', authHeader(authToken))
      ]);
      setGpus(gpuRes.data);
      setIdle(idleRes.data);
      setAnomalies(anomalyRes.data);
      setHistory(historyRes.data);
      setTrustProof(trustRes.data);
    } catch {
      setError('Failed to load dashboard data. Check backend status and credentials.');
    }
  };

  useEffect(() => {
    if (token) {
      loadDashboard(token);
    }
  }, [token]);

  if (!token) {
    return (
      <main className="container">
        <h1>ClusterPilot Advisor</h1>
        <p>AI-powered recommendation layer for GPU scheduling.</p>
        <LoginForm onLogin={(newToken, user) => { setToken(newToken); setUsername(user); }} />
      </main>
    );
  }

  return (
    <main className="container">
      <header className="header">
        <div>
          <h1>ClusterPilot Advisor</h1>
          <p>Welcome, {username} ({role})</p>
        </div>
        <button onClick={() => { setToken(''); setUsername(''); }}>Sign out</button>
      </header>

      {error && <p className="error">{error}</p>}
      <GpuTable gpus={gpus} />
      <RecommendationForm token={token} isAdmin={role === 'admin'} />
      <InsightsPanel idle={idle} anomalies={anomalies} history={history} trustProof={trustProof} />
    </main>
  );
}
