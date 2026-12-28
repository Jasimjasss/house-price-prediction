import { useEffect, useState } from 'react';
import { api } from '../services/api.js';
import { BarChart } from '../components/Charts.jsx';

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [history, setHistory] = useState([]);
  useEffect(() => {
    api.analytics().then(setData).catch(() => {});
    api.history().then((d) => setHistory(d.predictions)).catch(() => {});
  }, []);
  if (!data) return <p>Loading analytics…</p>;
  const avgPrediction = history.length
    ? history.reduce((sum, row) => sum + row.predicted_price_lakh, 0) / history.length : 0;
  return <section>
    <div className="kpis">
      <div className="card"><span>Dataset homes</span><b>{data.rows.toLocaleString()}</b></div>
      <div className="card"><span>Average price</span><b>₹{data.average_price_lakh} L</b></div>
      <div className="card"><span>Median price</span><b>₹{data.median_price_lakh} L</b></div>
      <div className="card"><span>Your predictions</span><b>{history.length}</b><small>avg ₹{avgPrediction.toFixed(1)} L</small></div>
    </div>
    <div className="grid2">
      <BarChart title="Average price by location" items={data.price_by_location} label="location" value="avg_price_lakh" />
      <BarChart title="Average price by BHK" items={data.price_by_bhk.map((x) => ({...x, label: `${x.bhk} BHK`}))} label="label" value="avg_price_lakh" />
    </div>
    <div className="card"><h3>Model comparison (held-out test data)</h3>
      <table><thead><tr><th>Model</th><th>MAE (lakh)</th><th>RMSE (lakh)</th><th>R²</th></tr></thead>
      <tbody>{data.model_results.map((row) => <tr key={row.model}><td>{row.model}</td><td>{row.mae_lakh}</td><td>{row.rmse_lakh}</td><td>{row.r2}</td></tr>)}</tbody></table>
      <p>Best model: <b>{data.best_model}</b>. Metrics are calculated on the actual test split.</p>
    </div>
  </section>;
}
