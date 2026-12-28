import { useEffect, useState } from 'react';
import { api } from '../services/api.js';

export default function History() {
  const [rows, setRows] = useState([]);
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState('newest');
  useEffect(() => {
    api.history(`?search=${encodeURIComponent(search)}&sort=${sort}`)
      .then((d) => setRows(d.predictions)).catch(() => setRows([]));
  }, [search, sort]);
  return <section className="card"><h2>Prediction history</h2>
    <div className="grid2">
      <input placeholder="Search location" value={search} onChange={(e) => setSearch(e.target.value)} />
      <select value={sort} onChange={(e) => setSort(e.target.value)}>
        <option value="newest">Newest first</option>
        <option value="price_high">Price: high to low</option>
        <option value="price_low">Price: low to high</option>
      </select>
    </div>
    {rows.length === 0 ? <p>No predictions yet. Make your first prediction.</p> :
    <table><thead><tr><th>Location</th><th>Sq ft</th><th>BHK</th><th>Predicted</th><th>When</th></tr></thead>
    <tbody>{rows.map((row) => <tr key={row.id}><td>{row.location}</td><td>{row.total_sqft}</td><td>{row.bhk}</td>
      <td>₹{row.predicted_price_lakh.toFixed(1)} L</td><td>{row.created_at}</td></tr>)}</tbody></table>}
  </section>;
}
