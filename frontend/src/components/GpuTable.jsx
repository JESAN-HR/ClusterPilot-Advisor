export default function GpuTable({ gpus }) {
  return (
    <div className="card">
      <h2>GPU Status</h2>
      <table>
        <thead>
          <tr>
            <th>GPU</th>
            <th>Model</th>
            <th>Utilization %</th>
            <th>Memory Used (GB)</th>
            <th>Total (GB)</th>
            <th>Power (W)</th>
            <th>Temp (°C)</th>
          </tr>
        </thead>
        <tbody>
          {gpus.map((gpu) => (
            <tr key={gpu.gpu_id}>
              <td>{gpu.gpu_id}</td>
              <td>{gpu.model_name}</td>
              <td>{gpu.utilization_pct.toFixed(1)}</td>
              <td>{gpu.memory_used_gb.toFixed(1)}</td>
              <td>{gpu.memory_total_gb.toFixed(1)}</td>
              <td>{gpu.power_watts.toFixed(1)}</td>
              <td>{gpu.temperature_c.toFixed(1)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
