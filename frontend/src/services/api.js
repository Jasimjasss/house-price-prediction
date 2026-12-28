import modelData from '../model.json';

const BASE = import.meta.env.VITE_API_URL || '';
const LOCAL_MODEL = import.meta.env.VITE_LOCAL_MODEL === 'true';

async function request(path, options) {
  const response = await fetch(`${BASE}${path}`, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed');
  return data;
}

// Netlify deployment: the trained Gradient Boosting model is exported to
// model.json and runs directly in the browser, so no backend server is
// needed. Locally, the Flask API is used instead.
function localPredict(body) {
  const numeric = modelData.numeric_features.map((name, i) => {
    const value = Number(body[name]);
    const filled = Number.isNaN(value) ? modelData.numeric_median[i] : value;
    return (filled - modelData.numeric_mean[i]) / modelData.numeric_scale[i];
  });
  const oneHot = [];
  modelData.categorical_features.forEach((name, i) => {
    modelData.categories[i].forEach((category) => {
      oneHot.push(body[name] === category ? 1 : 0);
    });
  });
  const features = [...numeric, ...oneHot];
  let price = modelData.init;
  for (const tree of modelData.trees) {
    let node = 0;
    while (tree.children_left[node] !== -1) {
      node = features[tree.feature[node]] <= tree.threshold[node]
        ? tree.children_left[node]
        : tree.children_right[node];
    }
    price += modelData.learning_rate * tree.value[node];
  }
  price = Math.max(price, 1);
  const record = {
    id: Date.now(),
    ...body,
    predicted_price_lakh: Math.round(price * 100) / 100,
    predicted_price_rupees: Math.round(price * 100000),
    model: modelData.model,
    input: body,
    created_at: new Date().toLocaleString('en-IN'),
    note: 'Estimate only, not a guaranteed selling price.',
  };
  const history = JSON.parse(localStorage.getItem('pricenest-history') || '[]');
  history.unshift(record);
  localStorage.setItem('pricenest-history', JSON.stringify(history.slice(0, 100)));
  return record;
}

function localHistory(params = '') {
  const query = new URLSearchParams(params.replace('?', ''));
  const search = (query.get('search') || '').toLowerCase();
  const sort = query.get('sort') || 'newest';
  let rows = JSON.parse(localStorage.getItem('pricenest-history') || '[]');
  if (search) rows = rows.filter((row) => row.location.toLowerCase().includes(search));
  if (sort === 'price_high') rows.sort((a, b) => b.predicted_price_lakh - a.predicted_price_lakh);
  if (sort === 'price_low') rows.sort((a, b) => a.predicted_price_lakh - b.predicted_price_lakh);
  return { predictions: rows };
}

export const api = LOCAL_MODEL
  ? {
      locations: async () => ({ locations: modelData.locations, area_types: modelData.area_types }),
      analytics: async () => modelData.analytics,
      history: async (params = '') => localHistory(params),
      predict: async (body) => localPredict(body),
    }
  : {
      locations: () => request('/api/locations'),
      analytics: () => request('/api/analytics'),
      history: (params = '') => request(`/api/history${params}`),
      predict: (body) => request('/api/predict', {
        method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body),
      }),
    };
