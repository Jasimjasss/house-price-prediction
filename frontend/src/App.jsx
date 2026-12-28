import { useState } from 'react';
import PredictForm from './components/PredictForm.jsx';
import Dashboard from './pages/Dashboard.jsx';
import History from './pages/History.jsx';

export default function App() {
  const [page, setPage] = useState('home');
  const [result, setResult] = useState(null);
  const [dark, setDark] = useState(false);
  return <div className={dark ? 'app dark' : 'app'}>
    <nav>
      <b>🏠 PriceNest AI</b>
      <div>
        {['home', 'dashboard', 'history', 'about'].map((name) =>
          <button key={name} className={page === name ? 'active' : ''} onClick={() => setPage(name)}>
            {name[0].toUpperCase() + name.slice(1)}</button>)}
        <button onClick={() => setDark(!dark)}>{dark ? '☀️ Light' : '🌙 Dark'}</button>
      </div>
    </nav>
    <main>
      {page === 'home' && <>
        <header className="hero">
          <h1>Know a home's price before you negotiate.</h1>
          <p>Machine learning trained on real Bengaluru housing listings estimates price from location, area, BHK, bathrooms and balconies.</p>
          <button onClick={() => document.getElementById('predict').scrollIntoView({behavior:'smooth'})}>Estimate my home</button>
        </header>
        <div id="predict" className="grid2">
          <PredictForm onResult={setResult} />
          <div className="card result">
            <h2>Estimated price</h2>
            {result ? <>
              <p className="price">₹{result.predicted_price_lakh.toFixed(1)} lakh</p>
              <p>₹{result.predicted_price_rupees.toLocaleString('en-IN')}</p>
              <p>{result.input.location} · {result.input.total_sqft} sq ft · {result.input.bhk} BHK</p>
              <p>Model: {result.model}</p><small>{result.note}</small>
            </> : <p>Choose a real example or enter property details, then click Predict Price.</p>}
          </div>
        </div>
        <div className="grid3">
          <div className="card"><h3>1. Enter details</h3><p>Location, area, BHK, bathrooms, balconies.</p></div>
          <div className="card"><h3>2. ML predicts</h3><p>Best model selected by test R² score.</p></div>
          <div className="card"><h3>3. Decide smarter</h3><p>Compare the estimate before buying or selling.</p></div>
        </div>
      </>}
      {page === 'dashboard' && <Dashboard />}
      {page === 'history' && <History />}
      {page === 'about' && <section className="card"><h2>About the model</h2>
        <p>Dataset: Bengaluru house listings (price in lakh rupees). Cleaning parses sq-ft ranges and units, extracts BHK, groups rare locations, and removes impossible homes.</p>
        <p>Models compared: Linear Regression, Random Forest, and XGBoost when available (otherwise Gradient Boosting). One-hot encoding handles location and area type. Metrics on the dashboard come from the held-out test split.</p>
        <p>Architecture: React frontend → Flask REST API → scikit-learn pipeline, with SQLite prediction history.</p>
      </section>}
    </main>
    <footer>PriceNest AI · Estimates only, not financial advice.</footer>
  </div>;
}
