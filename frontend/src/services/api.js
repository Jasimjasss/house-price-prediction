const BASE = import.meta.env.VITE_API_URL || '';
async function request(path, options) {
  const response = await fetch(`${BASE}${path}`, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Request failed');
  return data;
}
export const api = {
  locations: () => request('/api/locations'),
  analytics: () => request('/api/analytics'),
  history: (params = '') => request(`/api/history${params}`),
  predict: (body) => request('/api/predict', {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body),
  }),
};
