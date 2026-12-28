import { useEffect, useState } from 'react';
import { api } from '../services/api.js';

const EXAMPLES = {
  'Whitefield 3 BHK family apartment': {location:'Whitefield', area_type:'Super built-up  Area', total_sqft:1500, bhk:3, bath:3, balcony:2},
  'Electronic City 2 BHK starter home': {location:'Electronic City', area_type:'Built-up  Area', total_sqft:1056, bhk:2, bath:2, balcony:1},
  'Indiranagar premium 4 BHK': {location:'Indiranagar', area_type:'Super built-up  Area', total_sqft:3200, bhk:4, bath:4, balcony:3},
};

export default function PredictForm({onResult}) {
  const [locations, setLocations] = useState([]);
  const [areaTypes, setAreaTypes] = useState([]);
  const [form, setForm] = useState(EXAMPLES['Whitefield 3 BHK family apartment']);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => { api.locations().then((d) => { setLocations(d.locations); setAreaTypes(d.area_types); }).catch((e) => setError(e.message)); }, []);
  const set = (field, value) => setForm({...form, [field]: value});

  async function submit(event) {
    event.preventDefault(); setLoading(true); setError('');
    try { onResult(await api.predict(form)); }
    catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  return <form className="card form" onSubmit={submit}>
    <h2>Predict house price</h2>
    <label>Real example
      <select onChange={(e) => setForm(EXAMPLES[e.target.value])}>
        {Object.keys(EXAMPLES).map((name) => <option key={name}>{name}</option>)}
      </select>
    </label>
    <label>Location
      <select value={form.location} onChange={(e) => set('location', e.target.value)}>
        {locations.map((name) => <option key={name}>{name}</option>)}
      </select>
    </label>
    <label>Property / area type
      <select value={form.area_type} onChange={(e) => set('area_type', e.target.value)}>
        {areaTypes.map((name) => <option key={name}>{name}</option>)}
      </select>
    </label>
    <div className="grid2">
      <label>Area (sq ft)<input type="number" min="200" max="20000" value={form.total_sqft} onChange={(e) => set('total_sqft', e.target.value)} required /></label>
      <label>Bedrooms (BHK)<input type="number" min="1" max="10" value={form.bhk} onChange={(e) => set('bhk', e.target.value)} required /></label>
      <label>Bathrooms<input type="number" min="1" max="10" value={form.bath} onChange={(e) => set('bath', e.target.value)} required /></label>
      <label>Balconies<input type="number" min="0" max="5" value={form.balcony} onChange={(e) => set('balcony', e.target.value)} required /></label>
    </div>
    {error && <p className="error">{error}</p>}
    <button disabled={loading}>{loading ? 'Predicting…' : 'Predict Price'}</button>
  </form>;
}
